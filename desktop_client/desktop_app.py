"""
Aplicación de Escritorio - AutoSpa Detailing (v2.0)
Conectada en tiempo real a la API REST FastAPI.
"""
import customtkinter as ctk
from tkinter import messagebox
import requests

API_URL = "http://127.0.0.1:8000/api"

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class AutoSpaDesktopApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("AutoSpa Detailing - Panel de Control (Escritorio)")
        self.geometry("920x560")
        self.configure(fg_color="#0b1120")
        self.construir_interfaz()
        self.cargar_datos()

    def construir_interfaz(self):
        # Encabezado
        header = ctk.CTkFrame(self, fg_color="#162032", corner_radius=0)
        header.pack(fill="x")

        ctk.CTkLabel(
            header,
            text="AUTOSPA DETAILING • GESTIÓN DE PATIO",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color="#38bdf8",
        ).pack(side="left", padx=20, pady=15)

        ctk.CTkButton(
            header,
            text="↻ Actualizar",
            width=110,
            fg_color="#0284c7",
            command=self.cargar_datos,
        ).pack(side="right", padx=20, pady=15)

        # Barra de Métricas
        self.metrics_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.metrics_frame.pack(fill="x", padx=20, pady=(15, 5))

        self.lbl_total = self.crear_tarjeta_metrica("TOTAL CITAS", "0", "#94a3b8")
        self.lbl_pendientes = self.crear_tarjeta_metrica("PENDIENTES", "0", "#eab308")
        self.lbl_proceso = self.crear_tarjeta_metrica("EN PROCESO", "0", "#38bdf8")
        self.lbl_finalizadas = self.crear_tarjeta_metrica("FINALIZADAS", "0", "#22c55e")
        self.lbl_ingresos = self.crear_tarjeta_metrica("INGRESOS", "$0", "#a855f7")

        # Lista desplazable de vehículos
        self.scroll_frame = ctk.CTkScrollableFrame(
            self, fg_color="#162032", corner_radius=10
        )
        self.scroll_frame.pack(pady=15, padx=20, fill="both", expand=True)

    def crear_tarjeta_metrica(self, titulo, valor_inicial, color):
        card = ctk.CTkFrame(self.metrics_frame, fg_color="#162032", corner_radius=8)
        card.pack(side="left", expand=True, fill="x", padx=5)

        ctk.CTkLabel(
            card, text=titulo, font=ctk.CTkFont(size=11, weight="bold"), text_color=color
        ).pack(pady=(8, 0))

        lbl_valor = ctk.CTkLabel(
            card, text=valor_inicial, font=ctk.CTkFont(size=18, weight="bold")
        )
        lbl_valor.pack(pady=(2, 8))
        return lbl_valor

    def cargar_datos(self):
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()

        try:
            res_citas = requests.get(f"{API_URL}/citas", timeout=5)
            res_resumen = requests.get(f"{API_URL}/resumen", timeout=5)
            citas = res_citas.json()
            resumen = res_resumen.json()
        except Exception:
            messagebox.showerror(
                "Error de Conexión",
                "Asegúrate de que el servidor FastAPI esté encendido en la terminal.",
            )
            return

        # Actualizar tarjetas
        self.lbl_total.configure(text=str(resumen["total_citas"]))
        self.lbl_pendientes.configure(text=str(resumen["pendientes"]))
        self.lbl_proceso.configure(text=str(resumen["en_proceso"]))
        self.lbl_finalizadas.configure(text=str(resumen["finalizadas"]))
        ingresos_fmt = f"${resumen['ingresos_totales']:,.0f}".replace(",", ".")
        self.lbl_ingresos.configure(text=ingresos_fmt)

        if not citas:
            ctk.CTkLabel(
                self.scroll_frame,
                text="No hay vehículos registrados todavía.",
                text_color="#94a3b8",
            ).pack(pady=30)
            return

        for cita in citas:
            card = ctk.CTkFrame(self.scroll_frame, fg_color="#0f172a", corner_radius=8)
            card.pack(fill="x", pady=5, padx=8)

            valor_fmt = f"${cita['precio']:,.0f}".replace(",", ".")
            info = (
                f"#{cita['id']}  |  Placa: {cita['placa']}  |  {cita['cliente']}  |  "
                f"{cita['servicio']} ({valor_fmt})  |  Estado: {cita['estado']}"
            )
            ctk.CTkLabel(card, text=info, font=ctk.CTkFont(size=12)).pack(
                side="left", padx=12, pady=12
            )

            ctk.CTkButton(
                card,
                text="✕",
                width=35,
                fg_color="#dc2626",
                command=lambda cid=cita["id"]: self.eliminar_cita(cid),
            ).pack(side="right", padx=5)

            if cita["estado"] != "Finalizado":
                ctk.CTkButton(
                    card,
                    text="Finalizar",
                    width=80,
                    fg_color="#16a34a",
                    command=lambda cid=cita["id"]: self.cambiar_estado(cid, "Finalizado"),
                ).pack(side="right", padx=4)

            if cita["estado"] == "Pendiente":
                ctk.CTkButton(
                    card,
                    text="Procesar",
                    width=80,
                    fg_color="#0284c7",
                    command=lambda cid=cita["id"]: self.cambiar_estado(cid, "En Proceso"),
                ).pack(side="right", padx=4)

    def cambiar_estado(self, cita_id: int, nuevo_estado: str):
        try:
            res = requests.patch(
                f"{API_URL}/citas/{cita_id}/estado",
                params={"nuevo_estado": nuevo_estado},
                timeout=5,
            )
            if res.status_code == 200:
                self.cargar_datos()
            else:
                messagebox.showwarning("Aviso", "No se pudo actualizar el estado.")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def eliminar_cita(self, cita_id: int):
        if not messagebox.askyesno("Confirmar", f"¿Eliminar la cita #{cita_id}?"):
            return
        try:
            res = requests.delete(f"{API_URL}/citas/{cita_id}", timeout=5)
            if res.status_code == 200:
                self.cargar_datos()
        except Exception as e:
            messagebox.showerror("Error", str(e))


if __name__ == "__main__":
    app = AutoSpaDesktopApp()
    app.mainloop()