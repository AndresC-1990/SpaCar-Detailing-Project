"""
API REST Central - AutoSpa Detailing
Sistema multiplataforma de gestión de lavado y detallado vehicular.

Estándares aplicados:
- Código Limpio: Modularidad, nomenclatura significativa, docstrings y tipado estático.
- ISO 27001 (Seguridad): Validación de entradas con Pydantic y consultas SQL parametrizadas.
- ISO 25010 (Calidad del producto): Fiabilidad en manejo de errores y alta mantenibilidad.
"""

from contextlib import contextmanager
from datetime import datetime
from enum import Enum
import re
import sqlite3
from typing import Dict, List

from fastapi import FastAPI, HTTPException, Path, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, field_validator


# ==============================================================================
# 1. CONFIGURACIÓN GENERAL Y CONSTANTES
# ==============================================================================
DB_NAME = "autospa.db"

PRECIOS_SERVICIOS: Dict[str, float] = {
    "Lavado Básico": 25000.0,
    "Lavado Premium": 45000.0,
    "Polichado y Encerado": 120000.0,
    "Detallado Cerámico": 350000.0,
}


class EstadoCita(str, Enum):
    """Estados permitidos en el ciclo de vida de atención de un vehículo."""
    PENDIENTE = "Pendiente"
    EN_PROCESO = "En Proceso"
    FINALIZADO = "Finalizado"


# ==============================================================================
# 2. INICIALIZACIÓN DE LA APLICACIÓN FASTAPI
# ==============================================================================
app = FastAPI(
    title="AutoSpa Detailing API",
    description="Backend centralizado para Web, Escritorio y Móvil.",
    version="2.0.0",
)

# Habilitar CORS para permitir peticiones desde el cliente Web
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==============================================================================
# 3. GESTIÓN DE BASE DE DATOS (ISO 25010 - Fiabilidad)
# ==============================================================================
@contextmanager
def obtener_conexion():
    """Context manager que garantiza el cierre seguro de la conexión SQLite."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def inicializar_base_datos() -> None:
    """Crea la tabla principal si aún no existe."""
    with obtener_conexion() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS citas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                cliente TEXT NOT NULL,
                placa TEXT NOT NULL,
                servicio TEXT NOT NULL,
                precio REAL NOT NULL,
                estado TEXT NOT NULL,
                fecha TEXT NOT NULL
            )
            """
        )


inicializar_base_datos()


# ==============================================================================
# 4. MODELOS DE VALIDACIÓN (ISO 27001 - Integridad de Datos)
# ==============================================================================
class CitaCrearRequest(BaseModel):
    """Modelo de entrada para registrar una nueva cita."""
    cliente: str = Field(..., min_length=2, max_length=60, examples=["Laura Gómez"])
    placa: str = Field(..., min_length=5, max_length=10, examples=["ABC123"])
    servicio: str = Field(..., examples=["Lavado Premium"])

    @field_validator("cliente")
    @classmethod
    def limpiar_cliente(cls, valor: str) -> str:
        texto = valor.strip()
        if not texto:
            raise ValueError("El nombre del cliente no puede estar vacío.")
        return texto

    @field_validator("placa")
    @classmethod
    def validar_placa(cls, valor: str) -> str:
        placa_limpia = valor.upper().replace(" ", "").strip()
        if not re.match(r"^[A-Z0-9-]+$", placa_limpia):
            raise ValueError("La placa solo puede contener letras, números y guiones.")
        return placa_limpia

    @field_validator("servicio")
    @classmethod
    def validar_servicio(cls, valor: str) -> str:
        if valor not in PRECIOS_SERVICIOS:
            servicios_str = ", ".join(PRECIOS_SERVICIOS.keys())
            raise ValueError(f"Servicio inválido. Opciones permitidas: {servicios_str}")
        return valor


class CitaResponse(BaseModel):
    """Modelo de salida con la información completa de la cita."""
    id: int
    cliente: str
    placa: str
    servicio: str
    precio: float
    estado: EstadoCita
    fecha: str


class ResumenOperativoResponse(BaseModel):
    """Modelo de métricas rápidas para el negocio."""
    total_citas: int
    pendientes: int
    en_proceso: int
    finalizadas: int
    ingresos_totales: float


# ==============================================================================
# 5. ENDPOINTS DE LA API REST
# ==============================================================================
@app.get("/", tags=["Sistema"])
def verificar_salud():
    """Endpoint de verificación (Health Check) del servidor."""
    return {
        "sistema": "AutoSpa Detailing API",
        "estado": "Operativo",
        "version": "2.0.0",
    }


@app.get("/api/servicios", response_model=Dict[str, float], tags=["Servicios"])
def listar_servicios():
    """Retorna el catálogo de servicios de lavado y sus tarifas."""
    return PRECIOS_SERVICIOS


@app.get("/api/citas", response_model=List[CitaResponse], tags=["Citas"])
def obtener_citas():
    """Lista todas las citas ordenadas de la más reciente a la más antigua."""
    with obtener_conexion() as conn:
        filas = conn.execute("SELECT * FROM citas ORDER BY id DESC").fetchall()
        return [dict(fila) for fila in filas]


@app.post(
    "/api/citas",
    response_model=CitaResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Citas"],
)
def crear_cita(cita: CitaCrearRequest):
    """Registra una nueva cita aplicando reglas de negocio."""
    precio = PRECIOS_SERVICIOS[cita.servicio]
    estado_inicial = EstadoCita.PENDIENTE.value
    fecha_actual = datetime.now().strftime("%Y-%m-%d %H:%M")

    with obtener_conexion() as conn:
        cursor = conn.execute(
            """
            INSERT INTO citas (cliente, placa, servicio, precio, estado, fecha)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (cita.cliente, cita.placa, cita.servicio, precio, estado_inicial, fecha_actual),
        )
        nuevo_id = cursor.lastrowid

    return CitaResponse(
        id=nuevo_id,
        cliente=cita.cliente,
        placa=cita.placa,
        servicio=cita.servicio,
        precio=precio,
        estado=EstadoCita.PENDIENTE,
        fecha=fecha_actual,
    )


@app.patch("/api/citas/{cita_id}/estado", response_model=CitaResponse, tags=["Citas"])
def actualizar_estado_cita(
    cita_id: int = Path(..., gt=0, description="ID único de la cita"),
    nuevo_estado: EstadoCita = EstadoCita.EN_PROCESO,
):
    """Actualiza el estado de atención de un vehículo."""
    with obtener_conexion() as conn:
        cursor = conn.execute(
            "UPDATE citas SET estado = ? WHERE id = ?",
            (nuevo_estado.value, cita_id),
        )
        if cursor.rowcount == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No se encontró la cita con ID {cita_id}.",
            )
        fila = conn.execute("SELECT * FROM citas WHERE id = ?", (cita_id,)).fetchone()
        return dict(fila)


@app.delete("/api/citas/{cita_id}", status_code=status.HTTP_200_OK, tags=["Citas"])
def eliminar_cita(cita_id: int = Path(..., gt=0, description="ID único de la cita")):
    """Elimina una cita del sistema por su ID."""
    with obtener_conexion() as conn:
        cursor = conn.execute("DELETE FROM citas WHERE id = ?", (cita_id,))
        if cursor.rowcount == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No se encontró la cita con ID {cita_id}.",
            )
    return {"mensaje": f"Cita #{cita_id} eliminada correctamente."}


@app.get("/api/resumen", response_model=ResumenOperativoResponse, tags=["Métricas"])
def obtener_resumen_operativo():
    """Calcula métricas en tiempo real de operación e ingresos del AutoSpa."""
    with obtener_conexion() as conn:
        total = conn.execute("SELECT COUNT(*) FROM citas").fetchone()[0]
        pendientes = conn.execute(
            "SELECT COUNT(*) FROM citas WHERE estado = ?", (EstadoCita.PENDIENTE.value,)
        ).fetchone()[0]
        en_proceso = conn.execute(
            "SELECT COUNT(*) FROM citas WHERE estado = ?", (EstadoCita.EN_PROCESO.value,)
        ).fetchone()[0]
        finalizadas = conn.execute(
            "SELECT COUNT(*) FROM citas WHERE estado = ?", (EstadoCita.FINALIZADO.value,)
        ).fetchone()[0]
        ingresos = conn.execute(
            "SELECT COALESCE(SUM(precio), 0) FROM citas WHERE estado = ?",
            (EstadoCita.FINALIZADO.value,),
        ).fetchone()[0]

    return ResumenOperativoResponse(
        total_citas=total,
        pendientes=pendientes,
        en_proceso=en_proceso,
        finalizadas=finalizadas,
        ingresos_totales=float(ingresos),
    )