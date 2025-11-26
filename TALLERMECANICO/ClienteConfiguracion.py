import tkinter as tk
from tkinter import messagebox

class ClienteConfiguracion(tk.Frame):
    def __init__(self, parent, main_app):
        super().__init__(parent, bg=main_app.config_color_fondo)
        self.main_app = main_app

        tk.Label(
            self, text="CONFIGURACIÓN", font=("Arial", 18, "bold"),
            bg=main_app.config_color_fondo, fg=main_app.config_color_boton
        ).pack(pady=15)

        tk.Label(self, text="Aquí puedes agregar opciones\npara editar datos y contraseña",
                 font=("Arial", 14), bg=main_app.config_color_fondo,
                 fg=main_app.config_color_texto).pack(pady=20)

        tk.Button(self,
                  text="Cambiar contraseña",
                  bg=main_app.config_color_boton,
                  fg="white",
                  font=("Arial", 14, "bold"),
                  command=self.cambiar_contra
        ).pack(pady=10)

    def cambiar_contra(self):
        messagebox.showinfo("Configuración", "Aquí implementar cambio de contraseña.")
