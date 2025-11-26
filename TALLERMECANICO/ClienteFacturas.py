import tkinter as tk
from tkinter import ttk, messagebox

class ClienteFacturas(tk.Frame):
    def __init__(self, parent, main_app):
        super().__init__(parent, bg=main_app.config_color_fondo)
        self.main_app = main_app

        tk.Label(self,
            text="MIS FACTURAS",
            font=("Arial", 18, "bold"),
            bg=main_app.config_color_fondo,
            fg=main_app.config_color_boton
        ).pack(pady=15)

        columnas = ("ID", "Fecha", "Total", "Detalles")
        self.tabla = ttk.Treeview(self, columns=columnas, show="headings")

        for col in columnas:
            self.tabla.heading(col, text=col)
            self.tabla.column(col, width=150)

        self.tabla.pack(fill="both", expand=True, padx=10, pady=10)

        self.cargar_facturas()

    def cargar_facturas(self):
        for item in self.tabla.get_children():
            self.tabla.delete(item)

        self.main_app.cursor.execute("""
            SELECT id, fecha, total, descripcion
            FROM facturas
            WHERE id_cliente = ?
        """, (self.main_app.usuario_id,))

        for row in self.main_app.cursor.fetchall():
            self.tabla.insert("", "end", values=row)
