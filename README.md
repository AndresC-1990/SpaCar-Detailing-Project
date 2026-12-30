# 🚗 SpaCar-Detailing-Project

Sistema integral de gestión de citas y servicios para un centro de detallado automotriz (**AutoSpa**), desarrollado y evaluado bajo estándares de **Ingeniería de Calidad de Software (Norma IEEE)** y lineamientos **ISO 9001, ISO 25010, ISO 27001 e ISO 29119**.

---

## 👥 Integrantes del Equipo
* **Andres Felipe Castañeda H** — *Creador y desarrollador de backend, QA, Frontend web, Mobile & Escritorio y Doc IEEE*


---

## 🏗️ Arquitectura del Sistema

El proyecto está construido bajo una arquitectura cliente-servidor desacoplada compuesta por tres entornos integrados que consumen una misma API REST:

* **Backend API (`backend_api/`):** Servidor RESTful desarrollado en **Python (FastAPI + Uvicorn)** conectado a una base de datos relacional **SQLite** (`autospa.db`).
* **Entorno Web (`web_client/`):** Interfaz web responsiva construida con **HTML5, CSS3 y JavaScript**.
* **Entorno de Escritorio (`desktop_client/`):** Aplicación nativa en **Python (CustomTkinter)**, compilada en un ejecutable independiente para Windows (`dist/AutoSpaDesktop.exe`).
* **Entorno Móvil (`mobile_app/`):** Aplicación nativa para **Android (Kotlin + Android SDK + WebView)** que encapsula la interfaz web, compilada en un instalador funcional (`dist/AutoSpaMobile.apk`).

---

## 📂 Estructura del Repositorio

```text
SpaCar-Detailing-Project/
├── backend_api/               # API REST en FastAPI (main.py)
├── desktop_client/            # Código fuente app de escritorio (desktop_app.py)
├── web_client/                # Frontend web (index.html, styles.css, app.js)
├── mobile_app/                # Proyecto nativo Android Studio (Kotlin)
├── dist/                      # Entregables compilados listos para uso
│   ├── AutoSpaDesktop.exe     # Ejecutable de escritorio para Windows
│   └── AutoSpaMobile.apk      # Instalador para dispositivos Android
├── autospa.db                 # Base de datos SQLite
├── AutoSpaDesktop.spec        # Configuración de empaquetado PyInstaller
└── README.md                  # Documentación técnica del repositorio
```

---

## ⚙️ Requisitos e Instalación

### 1. Ejecutar el Backend (API REST)
Es necesario iniciar el servidor antes de utilizar cualquiera de los tres entornos cliente.

1. Abre una terminal en la raíz del proyecto.
2. Instala las dependencias (si no están instaladas):
   ```bash
   pip install fastapi uvicorn requests customtkinter
   ```
3. Inicia el servidor permitiendo conexiones locales y de red Wi-Fi:
   ```bash
   uvicorn backend_api.main:app --host 0.0.0.0 --port 8000 --reload
   ```
4. Verifica que esté activo ingresando a: `[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)`

### 2. Ejecutar la Aplicación Web
* **Opción rápida:** Abre la carpeta `web_client/` en VS Code, haz clic derecho en `index.html` y selecciona **Open with Live Server** (puerto `5500`).
* **Opción manual:** Abre directamente `web_client/index.html` en tu navegador web.

### 3. Ejecutar la Aplicación de Escritorio (`.exe`)
1. Asegúrate de que el **Backend** esté encendido.
2. Ve a la carpeta `dist/`.
3. Ejecuta el archivo **`AutoSpaDesktop.exe`**.

### 4. Instalar la Aplicación Móvil (`.apk`)
1. Transfiere el archivo **`dist/AutoSpaMobile.apk`** a tu dispositivo Android.
2. Instálalo habilitando el permiso de *instalar aplicaciones de fuentes desconocidas*.
3. **Nota de red:** Conecta el celular y el computador a la **misma red Wi-Fi**. Asegúrate de que en `web_client/app.js` (y en los `assets` de Android) la URL de la API apunte a la **IP local (IPv4)** de tu computador (ej. `[http://192.168.1.](http://192.168.1.)X:8000`).

---

## 📊 Calidad de Software y Normas Aplicadas

| Norma | Aplicación en el Proyecto |
| :--- | :--- |
| **ISO 9001** | Gestión de la calidad del proceso mediante estructura modular y control de versiones en DevOps. |
| **ISO 25010** | Evaluación de usabilidad (CustomTkinter), portabilidad (`.exe` y `.apk`) y mantenibilidad del código. |
| **ISO 27001** | Control de tiempos de espera (`timeout=5`) en peticiones HTTP, validación de entradas y confirmación de acciones destructivas. |
| **ISO 29119** | Ejecución de matriz de pruebas funcionales (CRUD de citas, conectividad y despliegue de binarios). |

---

## 🎥 Evidencias y Sustentación
* **Video de Sustentación:** [Pega aquí el enlace de YouTube/Drive con permisos públicos]
* **Documentación IEEE (`Proyecto`):** Adjunta en la plataforma académica.