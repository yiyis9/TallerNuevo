import tkinter as tk
from tkinter import ttk

class ClienteCatalogo(tk.Frame):
    def __init__(self, parent, main_app):
        super().__init__(parent, bg=main_app.config_color_fondo)
        self.main_app = main_app

        titulo = tk.Label(
            self, text=f"BIENVENIDO, {main_app.usuario_actual.upper()}",
            bg=main_app.config_color_fondo, fg="white",
            font=("Arial", 20, "bold")
        )
        titulo.pack(pady=20)

        # Marco del Treeview
        frame_tabla = tk.Frame(self, bg=main_app.config_color_secundario)
        frame_tabla.pack(fill="both", expand=True, padx=20, pady=20)

        columnas = ("ID", "Nombre", "Categoria", "Precio", "Stock", "Descripcion")

        self.tabla = ttk.Treeview(frame_tabla, columns=columnas, show="headings")
        self.tabla.pack(fill="both", expand=True)

        for col in columnas:
            self.tabla.heading(col, text=col)
            self.tabla.column(col, anchor="center")

        self.cargar_catalogo()

        # ---- BOTONES ABAJO ----
        cont_botones = tk.Frame(self, bg=main_app.config_color_fondo)
        cont_botones.pack(pady=15)

        tk.Button(cont_botones, text="Solicitar Cita",
                  bg=main_app.config_color_boton, fg="white",
                  font=("Arial", 14, "bold"),
                  command=lambda: main_app.cambiar_pantalla("cliente_citas")
                  ).pack(side="left", padx=10)

        tk.Button(cont_botones, text="Mis Facturas",
                  bg=main_app.config_color_boton, fg="white",
                  font=("Arial", 14, "bold"),
                  command=lambda: main_app.cambiar_pantalla("cliente_facturas")
                  ).pack(side="left", padx=10)

        tk.Button(cont_botones, text="Configuración",
                  bg=main_app.config_color_boton, fg="white",
                  font=("Arial", 14, "bold"),
                  command=lambda: main_app.cambiar_pantalla("cliente_configuracion")
                  ).pack(side="left", padx=10)

        tk.Button(cont_botones, text="Cerrar Sesión",
                  bg=main_app.config_color_boton, fg="white",
                  font=("Arial", 14, "bold"),
                  command=main_app.cerrar_sesion
                  ).pack(side="left", padx=10)

    # ------------------------------------------------
    # CARGA LOS PRODUCTOS DESDE LA BASE DE DATOS
    # ------------------------------------------------
    def cargar_catalogo(self):
        try:
            cursor = self.main_app.conexion.cursor()
            cursor.execute("SELECT id, nombre, categoria, precio, stock, descripcion FROM inventario")
            productos = cursor.fetchall()

            # Limpiar tabla
            for item in self.tabla.get_children():
                self.tabla.delete(item)

            # Insertar productos
            for producto in productos:
                self.tabla.insert("", "end", values=producto)

        except Exception as e:
            print("Error al cargar el catálogo:", e)
