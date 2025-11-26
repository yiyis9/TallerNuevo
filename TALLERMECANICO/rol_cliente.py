import tkinter as tk
from tkinter import ttk, messagebox


class RolCliente(tk.Frame):
    def __init__(self, parent, main_app):
        super().__init__(parent, bg=main_app.config_color_fondo)
        self.main_app = main_app
        self.grid(row=0, column=0, sticky="nsew")

        # -----------------------------
        # TÍTULO
        # -----------------------------
        titulo_frame = tk.Frame(self, bg=main_app.config_color_fondo)
        titulo_frame.pack(pady=20)

        tk.Label(
            titulo_frame,
            text=f"BIENVENIDO, {self.main_app.usuario_actual.upper()}",
            font=("Arial", 20, "bold"),
            bg=main_app.config_color_fondo,
            fg=main_app.config_color_boton
        ).pack()

        # -----------------------------
        # TABLA DE INVENTARIO
        # -----------------------------
        tabla_frame = tk.Frame(self, bg=main_app.config_color_secundario, bd=2, relief="ridge")
        tabla_frame.pack(fill="both", expand=True, padx=20, pady=20)

        columnas = ("ID", "Nombre", "Categoría", "Precio ($)", "Stock", "Descripción")
        self.tabla = ttk.Treeview(tabla_frame, columns=columnas, show="headings", height=14)

        # Encabezados
        for col in columnas:
            self.tabla.heading(col, text=col)

            if col == "Descripción":
                self.tabla.column(col, width=300)
            else:
                self.tabla.column(col, width=120)

        self.tabla.pack(fill="both", expand=True, padx=10, pady=10)

        # Cargar productos
        self.cargar_productos()

        # -----------------------------
        # BOTONES DEL PANEL DEL CLIENTE
        # -----------------------------
        botones_frame = tk.Frame(self, bg=main_app.config_color_fondo)
        botones_frame.pack(pady=15)

        # --- Solicitar cita ---
        tk.Button(
            botones_frame,
            text="Solicitar Cita",
            font=("Arial", 13, "bold"),
            width=18,
            bg=main_app.config_color_boton,
            fg="white",
            relief="flat",
            command=self.solicitar_cita
        ).pack(side="left", padx=10)

        # --- Facturación ---
        tk.Button(
            botones_frame,
            text="Mis Facturas",
            font=("Arial", 13, "bold"),
            width=18,
            bg=main_app.config_color_boton,
            fg="white",
            relief="flat",
            command=lambda: main_app.cambiar_pantalla("facturacion")
        ).pack(side="left", padx=10)

        # --- Configuración ---
        tk.Button(
            botones_frame,
            text="Configuración",
            font=("Arial", 13, "bold"),
            width=18,
            bg=main_app.config_color_boton,
            fg="white",
            relief="flat",
            command=lambda: main_app.cambiar_pantalla("configuracion")
        ).pack(side="left", padx=10)

        # --- Salir ---
        tk.Button(
            botones_frame,
            text="Cerrar Sesión",
            font=("Arial", 13, "bold"),
            width=18,
            bg="#e74c3c",
            fg="white",
            relief="flat",
            command=self.main_app.cerrar_sesion
        ).pack(side="left", padx=10)

    # ============================================================
    # CARGAR PRODUCTOS DEL INVENTARIO (solo con stock disponible)
    # ============================================================
    def cargar_productos(self):
        for row in self.tabla.get_children():
            self.tabla.delete(row)

        try:
            self.main_app.cursor.execute(
                "SELECT id, nombre, categoria, precio, stock, descripcion "
                "FROM inventario WHERE stock > 0"
            )
            for producto in self.main_app.cursor.fetchall():
                self.tabla.insert("", "end", values=producto)

        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cargar el inventario: {e}")

    # ============================================================
    # CAMBIAR A LA PANTALLA DE CITAS
    # ============================================================
    def solicitar_cita(self):
        self.main_app.cambiar_pantalla("citas")
        self.main_app.notificar("Redirigiendo a Solicitar Cita…")
