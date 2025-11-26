import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

class Reportes(tk.Frame):
    def __init__(self, parent, main_app):
        super().__init__(parent)
        self.main_app = main_app
        self.pack(fill="both", expand=True)

        # --- COLORES DINÁMICOS ---
        self.color_fondo = getattr(main_app, "config_color_fondo", "#1C2833")
        self.color_secundario = getattr(main_app, "config_color_secundario", "#212F3D")
        self.color_boton = getattr(main_app, "config_color_boton", "#1ABC9C")
        self.color_texto = getattr(main_app, "config_color_texto", "white")
        self.tamano_fuente = getattr(main_app, "config_tamano_fuente", 12)
        self.config(bg=self.color_fondo)

        # --- CONEXIÓN BD ---
        self.conexion = sqlite3.connect("taller_mecanico.db")
        self.cursor = self.conexion.cursor()

        # =============================================================
        # ICONO + TÍTULO
        # =============================================================
        titulo_frame = tk.Frame(self, bg=self.color_fondo)
        titulo_frame.pack(pady=15)

        icono = None
        if hasattr(self.main_app, "menu_lateral") and self.main_app.menu_lateral:
            icono = self.main_app.menu_lateral.iconos.get("Reportes")
        if icono:
            tk.Label(titulo_frame, image=icono, bg=self.color_fondo).pack(side="left", padx=8)

        tk.Label(
            titulo_frame,
            text="REPORTE GENERAL DEL TALLER",
            font=("Arial", 18, "bold"),
            bg=self.color_fondo,
            fg=self.color_boton
        ).pack(side="left")

        # =============================================================
        # FRAME PRINCIPAL
        # =============================================================
        frame = tk.Frame(self, bg=self.color_secundario, bd=2, relief="ridge")
        frame.pack(fill="both", expand=True, padx=20, pady=10)

        # --- BOTONES DE ACCIÓN ---
        botones_info = [
            ("Reporte de Ventas", self.reporte_ventas, self.color_boton),
            ("Servicios Realizados", self.reporte_servicios, "#117A65"),
            ("Piezas Más Usadas", self.reporte_inventario, "#884EA0")
        ]
        for i, (texto, comando, color) in enumerate(botones_info):
            tk.Button(frame, text=texto, command=comando,
                      bg=color, fg="white", font=("Arial", self.tamano_fuente, "bold"),
                      width=20, cursor="hand2").grid(row=0, column=i, padx=15, pady=15)

        # --- TABLA DE RESULTADOS ---
        self.tabla = ttk.Treeview(frame, columns=("col1", "col2", "col3"), show="headings", height=15)
        self.tabla.grid(row=1, column=0, columnspan=3, padx=20, pady=20, sticky="nsew")

        for col, ancho in zip(("col1", "col2", "col3"), (250, 250, 250)):
            self.tabla.heading(col, text=col.capitalize())
            self.tabla.column(col, width=ancho, anchor="center")

        # ESTILO TREEVIEW OSCURO
        estilo = ttk.Style()
        estilo.configure("Treeview",
                         background=self.color_secundario,
                         foreground=self.color_texto,
                         rowheight=25,
                         fieldbackground=self.color_secundario,
                         font=("Arial", self.tamano_fuente))
        estilo.configure("Treeview.Heading",
                         background=self.color_boton,
                         foreground=self.color_texto,
                         font=("Arial", self.tamano_fuente, "bold"))
        estilo.map("Treeview", background=[("selected", "#117A65")])

        # Expandir filas/columnas
        frame.rowconfigure(1, weight=1)
        frame.columnconfigure((0, 1, 2), weight=1)

    # --- LIMPIAR TABLA ---
    def limpiar_tabla(self):
        for fila in self.tabla.get_children():
            self.tabla.delete(fila)

    # --- REPORTE DE VENTAS ---
    def reporte_ventas(self):
        self.limpiar_tabla()
        try:
            self.cursor.execute("SELECT COUNT(*), SUM(total) FROM facturas")
            datos = self.cursor.fetchone()
            total_facturas = datos[0] or 0
            total_ventas = datos[1] or 0.0

            self.tabla.heading("col1", text="Tipo de Dato")
            self.tabla.heading("col2", text="Cantidad")
            self.tabla.heading("col3", text="Total ($)")
            self.tabla.insert("", "end", values=("Facturas Registradas", total_facturas, f"{total_ventas:.2f}"))
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo generar el reporte: {e}")

    # --- REPORTE DE SERVICIOS ---
    def reporte_servicios(self):
        self.limpiar_tabla()
        try:
            self.cursor.execute("SELECT servicio, COUNT(*) FROM ordenes_servicio GROUP BY servicio")
            resultados = self.cursor.fetchall()
            self.tabla.heading("col1", text="Servicio")
            self.tabla.heading("col2", text="Veces Realizado")
            self.tabla.heading("col3", text="")

            if resultados:
                for fila in resultados:
                    self.tabla.insert("", "end", values=(fila[0], fila[1], ""))
            else:
                self.tabla.insert("", "end", values=("Sin datos", "", ""))
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo generar el reporte: {e}")

    # --- REPORTE INVENTARIO (PIEZAS MÁS USADAS) ---
    def reporte_inventario(self):
        self.limpiar_tabla()
        try:
            self.cursor.execute("SELECT nombre, stock FROM inventario ORDER BY stock ASC LIMIT 10")
            resultados = self.cursor.fetchall()
            self.tabla.heading("col1", text="Pieza / Refacción")
            self.tabla.heading("col2", text="Existencia Actual")
            self.tabla.heading("col3", text="")

            if resultados:
                for fila in resultados:
                    self.tabla.insert("", "end", values=fila + ("",))
            else:
                self.tabla.insert("", "end", values=("Sin datos", "", ""))
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo generar el reporte: {e}")

    # =============================================================
    # MÉTODO DESTRUCCIÓN (opción 2)
    # =============================================================
    def destruir(self):
        self.conexion.close()
        self.destroy()
