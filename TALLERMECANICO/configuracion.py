import tkinter as tk
from tkinter import colorchooser, messagebox

class Configuracion(tk.Frame):
    def __init__(self, parent, usuario, main_app):
        super().__init__(parent, bg=main_app.config_color_fondo)
        self.main_app = main_app
        self.usuario = usuario

        # Guardar colores originales para modo oscuro
        self.color_fondo_original = main_app.config_color_fondo
        self.color_boton_original = main_app.config_color_boton
        self.color_texto_original = main_app.config_color_texto

        # Variables de configuración
        self.tamano_fuente = tk.IntVar(value=main_app.config_tamano_fuente)
        self.tamano_boton = tk.IntVar(value=main_app.config_tamano_botones)
        self.modo_oscuro = tk.BooleanVar(value=False)

        # ======== CONTENEDOR PRINCIPAL ========
        contenedor = tk.Frame(self, bg=main_app.config_color_fondo)
        contenedor.pack(expand=True, fill="both", padx=30, pady=10)

        # ======== TÍTULO ========
        frame_titulo = tk.Frame(contenedor, bg=main_app.config_color_fondo)
        frame_titulo.pack(pady=(0, 20))

        icono_cfg = main_app.iconos.get("Configuración / Perfil")
        if icono_cfg:
            tk.Label(frame_titulo, image=icono_cfg, bg=main_app.config_color_fondo)\
                .pack(side="left", padx=10)

        tk.Label(
            frame_titulo,
            text="Configuración del Sistema",
            bg=main_app.config_color_fondo,
            fg=main_app.config_color_boton,
            font=("Segoe UI", 24, "bold")
        ).pack(side="left")

        # ======== SECCIÓN DE COLORES ========
        frame_colores = tk.LabelFrame(
            contenedor,
            text="Personalización de colores",
            bg=main_app.config_color_fondo,
            fg=main_app.config_color_boton,
            font=("Segoe UI", 13, "bold"),
            padx=20, pady=15
        )
        frame_colores.pack(fill="x", pady=10)

        for texto, comando in [
            ("Cambiar color de fondo", self.cambiar_color_fondo),
            ("Cambiar color de botones", self.cambiar_color_boton),
            ("Cambiar color de texto", self.cambiar_color_texto)
        ]:
            tk.Button(
                frame_colores,
                text=texto,
                bg=main_app.config_color_boton,
                fg="white",
                font=("Segoe UI", 11, "bold"),
                command=comando
            ).pack(fill="x", pady=6)

        # ======== SECCIÓN DE ACCESIBILIDAD ========
        frame_accesibilidad = tk.LabelFrame(
            contenedor,
            text="Accesibilidad visual",
            bg=main_app.config_color_fondo,
            fg=main_app.config_color_boton,
            font=("Segoe UI", 13, "bold"),
            padx=20, pady=15
        )
        frame_accesibilidad.pack(fill="x", pady=10)

        # Tamaño del texto
        tk.Label(frame_accesibilidad, text="Tamaño del texto:",
                 bg=main_app.config_color_fondo,
                 fg=main_app.config_color_texto,
                 font=("Segoe UI", 11)).pack(pady=(5, 3))
        tk.Scale(frame_accesibilidad, from_=8, to=24, orient="horizontal",
                 variable=self.tamano_fuente,
                 bg=main_app.config_color_fondo,
                 fg=main_app.config_color_boton,
                 length=300,
                 highlightthickness=0,
                 troughcolor=main_app.config_color_secundario).pack(pady=5)

        # Tamaño de botones
        tk.Label(frame_accesibilidad, text="Tamaño de los botones:",
                 bg=main_app.config_color_fondo,
                 fg=main_app.config_color_texto,
                 font=("Segoe UI", 11)).pack(pady=(10, 3))
        tk.Scale(frame_accesibilidad, from_=8, to=24, orient="horizontal",
                 variable=self.tamano_boton,
                 bg=main_app.config_color_fondo,
                 fg=main_app.config_color_boton,
                 length=300,
                 highlightthickness=0,
                 troughcolor=main_app.config_color_secundario).pack(pady=5)

        # Modo oscuro
        tk.Checkbutton(frame_accesibilidad,
                       text="Activar modo oscuro",
                       variable=self.modo_oscuro,
                       onvalue=True, offvalue=False,
                       bg=main_app.config_color_fondo,
                       fg=main_app.config_color_texto,
                       selectcolor=main_app.config_color_fondo,
                       font=("Segoe UI", 11, "bold")).pack(pady=10)

        # ======== BOTÓN APLICAR CAMBIOS ========
        tk.Button(contenedor,
                  text="💾 Aplicar cambios",
                  bg="#117A65",
                  fg="white",
                  font=("Segoe UI", 13, "bold"),
                  command=self.aplicar_configuracion).pack(fill="x", pady=20, ipady=10)

    # ==============================
    # FUNCIONES DE CONFIGURACIÓN
    # ==============================
    def cambiar_color_fondo(self):
        color = colorchooser.askcolor(title="Seleccionar color de fondo")[1]
        if color:
            self.main_app.config_color_fondo = color
            self.color_fondo_original = color

    def cambiar_color_boton(self):
        color = colorchooser.askcolor(title="Seleccionar color de botones")[1]
        if color:
            self.main_app.config_color_boton = color
            self.color_boton_original = color

    def cambiar_color_texto(self):
        color = colorchooser.askcolor(title="Seleccionar color de texto")[1]
        if color:
            self.main_app.config_color_texto = color
            self.color_texto_original = color

    def aplicar_estilo_recursivo(self, widget):
        """Aplica estilos a todos los widgets dentro de un frame recursivamente"""
        for w in widget.winfo_children():
            if isinstance(w, (tk.Frame, tk.LabelFrame)):
                w.config(bg=self.main_app.config_color_fondo)
                self.aplicar_estilo_recursivo(w)
            elif isinstance(w, tk.Label):
                w.config(bg=self.main_app.config_color_fondo,
                         fg=self.main_app.config_color_texto,
                         font=("Segoe UI", self.main_app.config_tamano_fuente))
            elif isinstance(w, tk.Button):
                w.config(bg=self.main_app.config_color_boton,
                         fg="white",
                         font=("Segoe UI", self.main_app.config_tamano_botones))
            elif isinstance(w, tk.Scale):
                w.config(bg=self.main_app.config_color_fondo,
                         fg=self.main_app.config_color_boton,
                         troughcolor=self.main_app.config_color_secundario)
            elif isinstance(w, tk.Checkbutton):
                w.config(bg=self.main_app.config_color_fondo,
                         fg=self.main_app.config_color_texto,
                         selectcolor=self.main_app.config_color_fondo)

    def aplicar_configuracion(self):
        """Aplica los cambios globales al sistema"""
        self.main_app.config_tamano_fuente = self.tamano_fuente.get()
        self.main_app.config_tamano_botones = self.tamano_boton.get()

        # Modo oscuro
        if self.modo_oscuro.get():
            self.main_app.config_color_fondo = "#1C1C1C"
            self.main_app.config_color_boton = "#00BCD4"
            self.main_app.config_color_texto = "white"
        else:
            # Restaurar colores originales
            self.main_app.config_color_fondo = self.color_fondo_original
            self.main_app.config_color_boton = self.color_boton_original
            self.main_app.config_color_texto = self.color_texto_original

        # Aplicar estilos a todo el frame de contenido
        self.aplicar_estilo_recursivo(self.main_app.frame_contenido)

        # Actualizar menú lateral si existe
        if hasattr(self.main_app, "menu_lateral") and self.main_app.menu_lateral:
            self.main_app.menu_lateral.actualizar_colores_menu()

        self.main_app.actualizar_boton_toggle()
        self.main_app.contenedor_principal.config(bg=self.main_app.config_color_fondo)

        messagebox.showinfo("Configuración", "Cambios aplicados correctamente.")
