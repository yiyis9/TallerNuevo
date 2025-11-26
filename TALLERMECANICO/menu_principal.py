# menu_principal.py
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import os

class MenuPrincipal(tk.Frame):
    def __init__(self, parent, main_app):
        super().__init__(parent, bg=main_app.config_color_fondo, width=230)

        self.main_app = main_app
        self.menu_lateral_abierto = True
        self.botones_widgets = []

        # usa los iconos cargados en main_app (si existen)
        self.iconos = main_app.iconos

        # Toggle
        self.boton_toggle = tk.Button(
            self,
            text="☰",
            font=("Arial", 16, "bold"),
            bg=main_app.config_color_boton,
            fg=main_app.config_color_texto,
            width=3,
            height=1,
            relief="flat",
            command=self.toggle,
            cursor="hand2"
        )
        self.boton_toggle.pack(pady=15)

        # opciones
        self.botones = [
            ("Clientes", lambda: main_app.cambiar_pantalla("clientes")),
            ("Vehículos", lambda: main_app.cambiar_pantalla("vehiculos")),
            ("Inventario", lambda: main_app.cambiar_pantalla("inventario")),
            ("Órdenes de Servicio", lambda: main_app.cambiar_pantalla("ordenes")),
            ("Facturación", lambda: main_app.cambiar_pantalla("facturacion")),
            ("Citas", lambda: main_app.cambiar_pantalla("citas")),
            ("Reportes", lambda: main_app.cambiar_pantalla("reportes")),
            ("Configuración / Perfil", lambda: main_app.cambiar_pantalla("configuracion")),
            ("Cerrar Sesión", self.cerrar_sesion),
        ]

        for texto, comando in self.botones:
            boton = tk.Button(
                self,
                text="  " + texto,
                image=self.iconos.get(texto),
                compound="left",
                font=("Arial", 11, "bold"),
                bg=main_app.config_color_boton,
                fg=main_app.config_color_texto,
                relief="flat",
                width=210,
                height=45,
                cursor="hand2",
                anchor="w",
                padx=15,
                activebackground=main_app.config_color_secundario,
                activeforeground=main_app.config_color_texto,
                command=comando
            )
            boton.pack(pady=5, padx=10, fill="x")
            self.botones_widgets.append(boton)

        self.actualizar_colores_menu()

    def actualizar_colores_menu(self):
        self.configure(bg=self.main_app.config_color_fondo)
        try:
            self.boton_toggle.configure(bg=self.main_app.config_color_boton, fg=self.main_app.config_color_texto)
        except Exception:
            pass
        for boton in self.botones_widgets:
            try:
                boton.configure(bg=self.main_app.config_color_boton, fg=self.main_app.config_color_texto,
                                activebackground=self.main_app.config_color_secundario,
                                activeforeground=self.main_app.config_color_texto)
            except Exception:
                pass

    def toggle(self):
        if self.menu_lateral_abierto:
            self.pack_forget()
            self.menu_lateral_abierto = False
        else:
            self.pack(side="left", fill="y")
            self.menu_lateral_abierto = True
            self.actualizar_colores_menu()

    def cerrar_sesion(self):
        if messagebox.askyesno("Cerrar sesión", "¿Deseas cerrar sesión?"):
            self.main_app.cerrar_sesion()
