import tkinter as tk
from tkinter import ttk, messagebox

class ClienteCitas(tk.Frame):
    def __init__(self, parent, main_app, usuario):
        super().__init__(parent, bg=main_app.config_color_fondo)
        self.main_app = main_app
        self.usuario = usuario
        self.pack(fill="both", expand=True)

        # Encabezado
        tk.Label(
            self,
            text="MIS CITAS",
            font=("Arial", 20, "bold"),
            bg=main_app.config_color_fondo,
            fg=main_app.config_color_boton
        ).pack(pady=(20, 5))

        tk.Label(
            self,
            text="Consulta, solicita o administra tus citas",
            font=("Arial", 12),
            bg=main_app.config_color_fondo,
            fg="white"
        ).pack(pady=(0, 20))

        # Tabla
        tabla_frame = tk.Frame(self, bg=main_app.config_color_fondo)
        tabla_frame.pack(fill="both", expand=True, padx=20, pady=10)

        self.scroll_y = tk.Scrollbar(tabla_frame, orient="vertical")
        self.scroll_y.pack(side="right", fill="y")

        self.tabla = ttk.Treeview(
            tabla_frame,
            columns=("Fecha", "Hora", "Servicio", "Estado"),
            show="headings",
            yscrollcommand=self.scroll_y.set,
            height=12
        )
        self.tabla.pack(fill="both", expand=True)
        self.scroll_y.config(command=self.tabla.yview)

        for col in ("Fecha", "Hora", "Servicio", "Estado"):
            self.tabla.heading(col, text=col)
            self.tabla.column(col, width=150, anchor="center")

        # Botones
        botones_frame = tk.Frame(self, bg=main_app.config_color_fondo)
        botones_frame.pack(pady=15)

        tk.Button(
            botones_frame,
            text="Solicitar nueva cita",
            bg=main_app.config_color_boton,
            fg="white",
            font=("Arial", 12, "bold"),
            width=20,
            command=self.solicitar_cita
        ).pack(side="left", padx=10)

        tk.Button(
            botones_frame,
            text="Cancelar cita",
            bg="#E74C3C",
            fg="white",
            font=("Arial", 12, "bold"),
            width=20,
            command=self.cancelar_cita
        ).pack(side="left", padx=10)

        tk.Button(
            botones_frame,
            text="Actualizar lista",
            bg="#3498DB",
            fg="white",
            font=("Arial", 12, "bold"),
            width=20,
            command=self.cargar_citas
        ).pack(side="left", padx=10)

        self.cargar_citas()

    def cargar_citas(self):
        self.tabla.delete(*self.tabla.get_children())

        try:
            self.main_app.cursor.execute("""
                SELECT fecha, hora, servicio, estado
                FROM citas
                WHERE id_cliente = ?
            """, (self.usuario["id"],))   # ← corregido
            for row in self.main_app.cursor.fetchall():
                self.tabla.insert("", "end", values=row)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron cargar las citas: {e}")

    def solicitar_cita(self):
        messagebox.showinfo("Solicitar cita", "Aquí abrirás el formulario de nueva cita.")

    def cancelar_cita(self):
        seleccion = self.tabla.selection()
        if not seleccion:
            messagebox.showwarning("Cancelar cita", "Selecciona una cita para cancelar.")
            return

        valores = self.tabla.item(seleccion)["values"]
        confirmar = messagebox.askyesno(
            "Cancelar cita",
            f"¿Cancelar la cita del {valores[0]} a las {valores[1]}?"
        )

        if confirmar:
            try:
                self.main_app.cursor.execute("""
                    UPDATE citas
                    SET estado = 'Cancelada'
                    WHERE id_cliente = ? AND fecha = ? AND hora = ?
                """, (self.usuario["id"], valores[0], valores[1]))
                self.main_app.conexion.commit()
                self.cargar_citas()
                messagebox.showinfo("Cita cancelada", "La cita se ha cancelado correctamente.")
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo cancelar la cita: {e}")
