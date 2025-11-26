# cliente_menu.py
import tkinter as tk
from tkinter import messagebox

class ClienteMenu(tk.Frame):
    def __init__(self, parent, main_app):
        super().__init__(parent, bg=main_app.config_color_fondo, width=230)

        self.main_app = main_app
        self.menu_lateral_abierto = True
        self.botones_widgets = []

        # --------------------------------------------------------------
        # ICONOS EXACTOS (mismo nombre que en tu MenuPrincipal)
        # --------------------------------------------------------------
        self.iconos = main_app.iconos

        icono_catalogo = self.iconos.get("Inventario")     # catálogo = inventario
        icono_citas = self.iconos.get("Citas")
        icono_facturas = self.iconos.get("Facturación")
        icono_config = self.iconos.get("Configuración / Perfil")
        icono_salir = self.iconos.get("Cerrar Sesión")

        # --------------------------------------------------------------
        # BOTÓN TOGGLE IGUAL AL DEL SISTEMA
        # --------------------------------------------------------------
        self.boton_toggle = tk.Button(
            self,
            text="☰",
            font=("Arial", 16, "bold"),
            bg=main_app.config_color_boton,
            fg=main_app.config_color_texto,
            relief="flat",
            width=3,
            height=1,
            cursor="hand2",
            command=self.toggle
        )
        self.boton_toggle.pack(pady=10)

        # --------------------------------------------------------------
        # BOTONES DEL CLIENTE — TAMAÑO GRANDE COMO EL ADMIN
        # --------------------------------------------------------------
        botones = [
            ("Catálogo", icono_catalogo, lambda: main_app.cambiar_pantalla("cliente_catalogo")),
            ("Mis Citas", icono_citas, lambda: main_app.cambiar_pantalla("cliente_citas")),
            ("Mis Facturas", icono_facturas, lambda: main_app.cambiar_pantalla("cliente_facturas")),
            ("Configuración", icono_config, lambda: main_app.cambiar_pantalla("cliente_configuracion")),
            ("Salir", icono_salir, main_app.cerrar_sesion),
        ]

        for texto, icono, comando in botones:

            boton = tk.Button(
                self,
                text="  " + texto,
                image=icono,
                compound="left",
                font=("Arial", 11, "bold"),
                bg=main_app.config_color_boton,
                fg=main_app.config_color_texto,
                relief="flat",
                height=45,      # MISMO tamaño que tu admin
                anchor="w",
                padx=15,
                cursor="hand2",
                activebackground=main_app.config_color_secundario,
                activeforeground=main_app.config_color_texto,
                command=comando
            )
            boton.pack(fill="x", padx=10, pady=5)
            self.botones_widgets.append(boton)

        self.actualizar_colores_menu()

        # -------------------------------------
        # EVITA DUPLICADOS: solo se empaca una vez aquí
        # -------------------------------------
        self.pack(side="left", fill="y")

    # ==========================================================================
    # COLORES
    # ==========================================================================
    def actualizar_colores_menu(self):
        self.configure(bg=self.main_app.config_color_fondo)

        self.boton_toggle.configure(
            bg=self.main_app.config_color_boton,
            fg=self.main_app.config_color_texto
        )

        for b in self.botones_widgets:
            b.configure(
                bg=self.main_app.config_color_boton,
                fg=self.main_app.config_color_texto,
                activebackground=self.main_app.config_color_secundario,
                activeforeground=self.main_app.config_color_texto
            )

    # ==========================================================================
    # TOGGLE DEL MENÚ LATERAL
    # ==========================================================================
    def toggle(self):
        if self.menu_lateral_abierto:
            self.pack_forget()
            self.menu_lateral_abierto = False
        else:
            self.pack(side="left", fill="y")
            self.menu_lateral_abierto = True
            self.actualizar_colores_menu()
