import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

class Citas(tk.Frame):
    def __init__(self, parent, main_app):
        super().__init__(parent, bg=main_app.config_color_fondo)
        self.main_app = main_app
        self.conexion = main_app.conexion
        self.cursor = main_app.cursor
        self.pack(fill="both", expand=True)

        # --- Variables ---
        self.cliente = tk.StringVar()
        self.fecha = tk.StringVar()
        self.hora = tk.StringVar()
        self.servicio = tk.StringVar(value="Mantenimiento")

        # --- Crear tabla SQLite ---
        self.crear_tabla()

        # =============================================================
        #  ICONO + TÍTULO
        # =============================================================
        icono = None
        if hasattr(self.main_app, "menu_lateral") and self.main_app.menu_lateral:
            icono = self.main_app.menu_lateral.iconos.get("Citas")

        titulo_frame = tk.Frame(self, bg=main_app.config_color_fondo)
        titulo_frame.pack(pady=15)

        if icono:
            tk.Label(
                titulo_frame,
                image=icono,
                bg=main_app.config_color_fondo
            ).pack(side="left", padx=8)

        tk.Label(
            titulo_frame,
            text="AGENDAR CITAS DE SERVICIO",
            font=("Arial", 18, "bold"),
            bg=main_app.config_color_fondo,
            fg=main_app.config_color_boton
        ).pack(side="left")

        # =============================================================
        #  MARCO PRINCIPAL
        # =============================================================
        frame = tk.Frame(self, bg=main_app.config_color_secundario, bd=2, relief="ridge")
        frame.pack(padx=20, pady=10, fill="both", expand=True)

        # =============================================================
        #  FORMULARIO
        # =============================================================
        tk.Label(frame, text="Cliente:", font=("Arial", 12, "bold"),
                 bg=main_app.config_color_secundario, fg="white")\
            .grid(row=0, column=0, padx=10, pady=10, sticky="w")
        tk.Entry(frame, textvariable=self.cliente, width=30).grid(row=0, column=1, padx=10, pady=10)

        tk.Label(frame, text="Fecha (AAAA-MM-DD):", font=("Arial", 12, "bold"),
                 bg=main_app.config_color_secundario, fg="white")\
            .grid(row=1, column=0, padx=10, pady=10, sticky="w")
        tk.Entry(frame, textvariable=self.fecha, width=30).grid(row=1, column=1, padx=10, pady=10)

        tk.Label(frame, text="Hora (HH:MM):", font=("Arial", 12, "bold"),
                 bg=main_app.config_color_secundario, fg="white")\
            .grid(row=2, column=0, padx=10, pady=10, sticky="w")
        tk.Entry(frame, textvariable=self.hora, width=30).grid(row=2, column=1, padx=10, pady=10)

        tk.Label(frame, text="Servicio:", font=("Arial", 12, "bold"),
                 bg=main_app.config_color_secundario, fg="white")\
            .grid(row=3, column=0, padx=10, pady=10, sticky="w")

        combo_servicio = ttk.Combobox(
            frame,
            textvariable=self.servicio,
            values=[
                "Mantenimiento", "Cambio de aceite", "Frenos",
                "Suspensión", "Motor", "Diagnóstico"
            ],
            state="readonly",
            width=28
        )
        combo_servicio.grid(row=3, column=1, padx=10, pady=10)
        combo_servicio.current(0)

        # =============================================================
        #  BOTONES
        # =============================================================
        botones = [
            ("Registrar Cita", self.registrar_cita, main_app.config_color_boton),
            ("Mostrar Citas", self.mostrar_citas, "#117A65"),
            ("Eliminar Cita", self.eliminar_cita, "#922B21")
        ]

        boton_frame = tk.Frame(frame, bg=main_app.config_color_secundario)
        boton_frame.grid(row=4, column=0, columnspan=2, pady=15)

        for texto, comando, color in botones:
            tk.Button(
                boton_frame,
                text=texto,
                command=comando,
                bg=color,
                fg="white",
                font=("Arial", 12, "bold"),
                width=18,
                cursor="hand2"
            ).pack(side="left", padx=10)

        # =============================================================
        #  TABLA DE CITAS
        # =============================================================
        self.tabla = ttk.Treeview(
            frame,
            columns=("id", "cliente", "fecha", "hora", "servicio"),
            show="headings",
            height=10
        )
        self.tabla.grid(row=5, column=0, columnspan=2, padx=20, pady=10)

        columnas = ("id", "cliente", "fecha", "hora", "servicio")
        anchos = (50, 200, 120, 100, 180)

        for col, ancho in zip(columnas, anchos):
            self.tabla.heading(col, text=col.capitalize())
            self.tabla.column(col, width=ancho)

        self.mostrar_citas()  # mostrar las citas existentes al abrir la pantalla

    # =============================================================
    #  FUNCIONES DE BASE DE DATOS
    # =============================================================
    def crear_tabla(self):
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS citas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                cliente TEXT NOT NULL,
                fecha TEXT NOT NULL,
                hora TEXT NOT NULL,
                servicio TEXT NOT NULL
            )
        """)
        self.conexion.commit()

    def registrar_cita(self):
        if not self.cliente.get() or not self.fecha.get() or not self.hora.get():
            messagebox.showerror("Error", "Todos los campos son obligatorios")
            return

        # Validar formato fecha/hora
        try:
            datetime.strptime(self.fecha.get(), "%Y-%m-%d")
            datetime.strptime(self.hora.get(), "%H:%M")
        except ValueError:
            messagebox.showerror("Error", "Formato incorrecto (Ej: 2025-11-10 / 14:30)")
            return

        self.cursor.execute(
            "INSERT INTO citas (cliente, fecha, hora, servicio) VALUES (?, ?, ?, ?)",
            (self.cliente.get(), self.fecha.get(), self.hora.get(), self.servicio.get())
        )
        self.conexion.commit()

        messagebox.showinfo("Éxito", "Cita registrada correctamente")
        self.mostrar_citas()
        self.limpiar_campos()

    def mostrar_citas(self):
        for fila in self.tabla.get_children():
            self.tabla.delete(fila)

        self.cursor.execute("SELECT * FROM citas")
        for fila in self.cursor.fetchall():
            self.tabla.insert("", "end", values=fila)

    def eliminar_cita(self):
        seleccion = self.tabla.selection()
        if not seleccion:
            messagebox.showwarning("Atención", "Selecciona una cita para eliminar")
            return

        id_cita = self.tabla.item(seleccion)["values"][0]

        if messagebox.askyesno("Eliminar", "¿Seguro que deseas eliminar esta cita?"):
            self.cursor.execute("DELETE FROM citas WHERE id = ?", (id_cita,))
            self.conexion.commit()

            self.mostrar_citas()
            messagebox.showinfo("Eliminado", "Cita eliminada correctamente")

    def limpiar_campos(self):
        self.cliente.set("")
        self.fecha.set("")
        self.hora.set("")
        self.servicio.set("Mantenimiento")
