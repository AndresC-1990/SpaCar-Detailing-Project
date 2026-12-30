/**
 * Cliente Web - AutoSpa Detailing
 * Consume la API REST FastAPI (v2.0.0) con manejo de errores y actualización de métricas.
 */
const API_URL = "http://127.0.0.1:8000/api";

// Formatear moneda a pesos colombianos (COP)
function formatearMoneda(valor) {
    return new Intl.NumberFormat("es-CO", {
        style: "currency",
        currency: "COP",
        maximumFractionDigits: 0
    }).format(valor);
}

// Mostrar notificación temporal en el formulario
function mostrarAlerta(texto, tipo) {
    const mensaje = document.getElementById("mensaje");
    mensaje.textContent = texto;
    mensaje.className = `alert ${tipo}`;
    setTimeout(() => {
        mensaje.classList.add("hidden");
    }, 4000);
}

// Actualizar indicador de conexión con el servidor
function actualizarEstadoServidor(enLinea) {
    const indicador = document.getElementById("apiStatus");
    if (enLinea) {
        indicador.className = "status-indicator online";
        indicador.innerHTML = `<span class="dot"></span> Servidor Activo (v2.0)`;
    } else {
        indicador.className = "status-indicator offline";
        indicador.innerHTML = `<span class="dot"></span> Servidor Desconectado`;
    }
}

// Cargar métricas desde /api/resumen
async function cargarMetricas() {
    try {
        const res = await fetch(`${API_URL}/resumen`);
        if (!res.ok) throw new Error("Error al obtener métricas");
        const data = await res.json();

        document.getElementById("metricTotal").textContent = data.total_citas;
        document.getElementById("metricPendientes").textContent = data.pendientes;
        document.getElementById("metricProceso").textContent = data.en_proceso;
        document.getElementById("metricFinalizadas").textContent = data.finalizadas;
        document.getElementById("metricIngresos").textContent = formatearMoneda(data.ingresos_totales);
        actualizarEstadoServidor(true);
    } catch (error) {
        console.error(error);
        actualizarEstadoServidor(false);
    }
}

// Cargar lista de citas desde /api/citas
async function cargarCitas() {
    const tbody = document.getElementById("tablaCitas");
    try {
        const res = await fetch(`${API_URL}/citas`);
        if (!res.ok) throw new Error("Error al obtener citas");
        const citas = await res.json();

        tbody.innerHTML = "";
        if (citas.length === 0) {
            tbody.innerHTML = `<tr><td colspan="7" class="empty-row">No hay vehículos registrados todavía.</td></tr>`;
            return;
        }

        citas.forEach(cita => {
            const tr = document.createElement("tr");
            tr.innerHTML = `
                <td>#${cita.id}</td>
                <td><strong>${cita.placa}</strong></td>
                <td>${cita.cliente}</td>
                <td>${cita.servicio}</td>
                <td>${formatearMoneda(cita.precio)}</td>
                <td><span class="badge badge-${cita.estado}">${cita.estado}</span></td>
                <td>
                    <div class="actions-cell">
                        ${cita.estado !== "En Proceso" && cita.estado !== "Finalizado"
                            ? `<button class="btn-action btn-process" onclick="cambiarEstado(${cita.id}, 'En Proceso')">Procesar</button>`
                            : ""
                        }
                        ${cita.estado !== "Finalizado"
                            ? `<button class="btn-action btn-finish" onclick="cambiarEstado(${cita.id}, 'Finalizado')">Finalizar</button>`
                            : ""
                        }
                        <button class="btn-action btn-delete" onclick="eliminarCita(${cita.id})" title="Eliminar cita">✕</button>
                    </div>
                </td>
            `;
            tbody.appendChild(tr);
        });

        await cargarMetricas();
    } catch (error) {
        console.error("Error de conexión:", error);
        tbody.innerHTML = `<tr><td colspan="7" class="empty-row">No se pudo conectar con la API. Verifica que uvicorn esté corriendo.</td></tr>`;
        actualizarEstadoServidor(false);
    }
}

// Registrar nueva cita (POST /api/citas)
document.getElementById("citaForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const payload = {
        cliente: document.getElementById("cliente").value.trim(),
        placa: document.getElementById("placa").value.trim().toUpperCase(),
        servicio: document.getElementById("servicio").value
    };

    try {
        const res = await fetch(`${API_URL}/citas`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });

        if (!res.ok) {
            const errData = await res.json();
            throw new Error(errData.detail?.[0]?.msg || "Datos inválidos. Verifica la placa y el nombre.");
        }

        mostrarAlerta("Reserva registrada correctamente.", "success");
        e.target.reset();
        await cargarCitas();
    } catch (err) {
        mostrarAlerta(err.message, "error");
    }
});

// Cambiar estado de una cita (PATCH /api/citas/{id}/estado)
async function cambiarEstado(id, nuevoEstado) {
    try {
        const url = `${API_URL}/citas/${id}/estado?nuevo_estado=${encodeURIComponent(nuevoEstado)}`;
        const res = await fetch(url, { method: "PATCH" });
        if (!res.ok) throw new Error("No se pudo actualizar el estado.");
        await cargarCitas();
    } catch (err) {
        mostrarAlerta(err.message, "error");
    }
}

// Eliminar cita (DELETE /api/citas/{id})
async function eliminarCita(id) {
    if (!confirm(`¿Seguro que deseas eliminar la cita #${id}?`)) return;
    try {
        const res = await fetch(`${API_URL}/citas/${id}`, { method: "DELETE" });
        if (!res.ok) throw new Error("No se pudo eliminar la cita.");
        await cargarCitas();
    } catch (err) {
        mostrarAlerta(err.message, "error");
    }
}

document.getElementById("btnRefrescar").addEventListener("click", cargarCitas);

// Carga inicial
cargarCitas();