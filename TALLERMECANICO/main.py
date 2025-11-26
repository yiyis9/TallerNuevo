# main.py
import os
import tkinter as tk
import sqlite3

# Importar pantallas (mantén tus archivos con estos nombres)
from Login import Login
from menu_principal import MenuPrincipal
from clientes import Clientes
from vehiculos import Vehiculos
from inventario import Inventario
from ordenes_servicio import OrdenesServicio
from facturacion import Facturacion
from citas import Citas
from reportes import Reportes
from configuracion import Configuracion

# Pantallas cliente (asegúrate de tener estos archivos)
from rol_cliente import RolCliente
from ClienteCatalogo import ClienteCatalogo
from ClienteCitas import ClienteCitas
from ClienteConfiguracion import ClienteConfiguracion
from ClienteFacturas import ClienteFacturas
from ClienteMenu import ClienteMenu



def cargar_icono_local(nombre, size=(28, 28)):
    posibles_carpetas = ["iconos", "imagenes", os.getcwd()]
    ruta_encontrada = None
    for carpeta in posibles_carpetas:
        ruta = os.path.join(carpeta, nombre)
        if os.path.exists(ruta):
            ruta_encontrada = ruta
            break

    if not ruta_encontrada:
        ruta = os.path.join(os.getcwd(), nombre)
        if os.path.exists(ruta):
            ruta_encontrada = ruta

    if not ruta_encontrada:
        # No abortamos, devolvemos None y el widget seguirá sin icono
        print(f"[cargar_icono_local] No se encontró: {nombre} en {posibles_carpetas}")
        return None

    try:
        from PIL import Image, ImageTk
        img = Image.open(ruta_encontrada)
        img = img.resize(size, Image.LANCZOS)
        return ImageTk.PhotoImage(img)
    except Exception:
        try:
            return tk.PhotoImage(file=ruta_encontrada)
        except Exception as e:
            print(f"[cargar_icono_local] No se pudo cargar {ruta_encontrada}: {e}")
            return None


class MainApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema - Taller Mecánico")
        self.root.geometry("1024x768")
        try:
            self.root.state("zoomed")
        except Exception:
            pass

        # BD
        self.conexion = sqlite3.connect("taller_mecanico.db")
        self.cursor = self.conexion.cursor()
        print("✅ Conexión a la base de datos exitosa")

        # Tema / configuración
        self.config_color_fondo = "#1C2833"
        self.config_color_secundario = "#212F3D"
        self.config_color_boton = "#1ABC9C"
        self.config_color_texto = "white"
        self.config_tamano_fuente = 12
        self.config_tamano_botones = 12

        # Sesión
        self.usuario_actual = None
        self.usuario_actual_rol = None
        self.menu_lateral = None
        self.pantalla_actual = None

        # Iconos (misma colección para admin y cliente)
        self.iconos = {
            "Clientes": cargar_icono_local("clientes.png"),
            "Vehículos": cargar_icono_local("vehiculos.png"),
            "Inventario": cargar_icono_local("inventario.png"),
            "Órdenes de Servicio": cargar_icono_local("ordenes.png"),
            "Facturación": cargar_icono_local("facturacion.png"),
            "Citas": cargar_icono_local("citas.png"),
            "Reportes": cargar_icono_local("reportes.png"),
            "Configuración / Perfil": cargar_icono_local("configuracion.png"),
            "Cerrar Sesión": cargar_icono_local("salir.png"),
            # iconos adicionales para cliente si tienes:
            "Catálogo": cargar_icono_local("catalogo.png"),
        }

        # Contenedores
        self.contenedor_principal = tk.Frame(self.root, bg=self.config_color_fondo)
        self.contenedor_principal.pack(fill="both", expand=True)

        self.frame_contenido = tk.Frame(self.contenedor_principal, bg=self.config_color_fondo)
        self.frame_contenido.pack(fill="both", expand=True, side="left")

        # Botón toggle global (opcional)
        self.boton_toggle = tk.Button(
            self.root, text="☰", font=("Arial", 16, "bold"),
            bg=self.config_color_boton, fg=self.config_color_texto, width=4, height=1,
            relief="flat", command=self.toggle_menu
        )
        # ubicación flexible
        try:
            self.boton_toggle.place(x=1120, y=10)
        except Exception:
            self.boton_toggle.pack(anchor="ne", padx=10, pady=8)

        # Mostrar login
        self.cambiar_pantalla("Login")

    # Toggle del menú lateral (muestra/oculta el menu actual)
    def toggle_menu(self):
        if self.menu_lateral:
            try:
                if self.menu_lateral.winfo_ismapped():
                    self.menu_lateral.pack_forget()
                else:
                    self.menu_lateral.pack(side="left", fill="y")
                    self._aplicar_estilo_pantalla(self.menu_lateral)
            except Exception:
                pass

    # Reconstruye el menú lateral según rol
    def actualizar_menu_lateral(self):
        if self.menu_lateral:
            try:
                self.menu_lateral.destroy()
            except Exception:
                pass
            self.menu_lateral = None

        if self.usuario_actual:
            if self.usuario_actual_rol == "Cliente":
                # ClienteMenu reutiliza los iconos de self.iconos
                self.menu_lateral = ClienteMenu(self.contenedor_principal, self)
            else:
                self.menu_lateral = MenuPrincipal(self.contenedor_principal, self)

            try:
                if not self.menu_lateral.winfo_ismapped():
                    self.menu_lateral.pack(side="left", fill="y")
            except Exception:
                try:
                    self.menu_lateral.pack(side="left", fill="y")
                except Exception:
                    pass
            self._aplicar_estilo_pantalla(self.menu_lateral)

    # Cambiar pantallas (central)
    def cambiar_pantalla(self, nueva_pantalla):
        # destruye contenido actual
        for w in self.frame_contenido.winfo_children():
            w.destroy()

        # mostrar u ocultar el menú lateral según si el usuario está logueado
        if self.usuario_actual and nueva_pantalla != "Login":
            self.actualizar_menu_lateral()
        else:
            if self.menu_lateral:
                try:
                    self.menu_lateral.pack_forget()
                except Exception:
                    pass

        pantalla = None

        # Selección de pantalla por rol y nombre
        if nueva_pantalla == "Login":
            pantalla = Login(self.frame_contenido, self)
        elif nueva_pantalla == "clientes":
            pantalla = Clientes(self.frame_contenido, self)
        elif nueva_pantalla == "vehiculos":
            pantalla = Vehiculos(self.frame_contenido, self)
        elif nueva_pantalla == "inventario":
            if self.usuario_actual_rol == "Cliente":
                pantalla = ClienteCatalogo(self.frame_contenido, self)
            else:
                pantalla = Inventario(self.frame_contenido, self)
        elif nueva_pantalla == "ordenes":
            pantalla = OrdenesServicio(self.frame_contenido, self)
        elif nueva_pantalla == "facturacion":
            if self.usuario_actual_rol == "Cliente":
                pantalla = ClienteFacturas(self.frame_contenido, self.usuario_actual)
            else:
                pantalla = Facturacion(self.frame_contenido, self.usuario_actual_rol, self.usuario_actual)
        elif nueva_pantalla == "citas":
            if self.usuario_actual_rol == "Cliente":
                pantalla = ClienteCitas(self.frame_contenido, self.usuario_actual)
            else:
                pantalla = Citas(self.frame_contenido, self)
        elif nueva_pantalla == "reportes":
            pantalla = Reportes(self.frame_contenido, self)
        elif nueva_pantalla == "configuracion":
            if self.usuario_actual_rol == "Cliente":
                pantalla = ClienteConfiguracion(self.frame_contenido, self.usuario_actual)
            else:
                pantalla = Configuracion(self.frame_contenido, self.usuario_actual, self)
        elif nueva_pantalla == "rol_cliente":
            pantalla = RolCliente(self.frame_contenido, self)
        elif nueva_pantalla == "cliente_catalogo":
            pantalla = ClienteCatalogo(self.frame_contenido, self)
        elif nueva_pantalla == "cliente_citas":
            pantalla = ClienteCitas(self.frame_contenido, self.usuario_actual)
        elif nueva_pantalla == "cliente_facturas":
            pantalla = ClienteFacturas(self.frame_contenido, self.usuario_actual)
        elif nueva_pantalla == "cliente_configuracion":
            pantalla = ClienteConfiguracion(self.frame_contenido, self.usuario_actual)

        # mostrar pantalla
        self.pantalla_actual = pantalla
        if pantalla:
            pantalla.pack(fill="both", expand=True)
            self._aplicar_estilo_pantalla(pantalla)

    # aplicar tema a widgets recursivamente
    def _aplicar_estilo_pantalla(self, frame):
        for widget in frame.winfo_children():
            try:
                if isinstance(widget, tk.Label):
                    widget.configure(bg=self.config_color_fondo, fg=self.config_color_texto,
                                     font=("Arial", self.config_tamano_fuente))
                elif isinstance(widget, tk.Button):
                    widget.configure(bg=self.config_color_boton, fg=self.config_color_texto,
                                     font=("Arial", self.config_tamano_botones, "bold"),
                                     relief="flat", activebackground=self.config_color_secundario,
                                     activeforeground=self.config_color_texto)
                elif isinstance(widget, tk.Frame):
                    widget.configure(bg=self.config_color_fondo)
                elif isinstance(widget, tk.Entry):
                    widget.configure(bg="#2C3E50", fg="white", insertbackground="white")
            except Exception:
                pass
            if widget.winfo_children():
                self._aplicar_estilo_pantalla(widget)

    def notificar(self, mensaje):
        print(f"🔔 {mensaje}")
        try:
            self.root.bell()
        except Exception:
            pass

    def iniciar_sesion(self, usuario, rol=None):
        self.usuario_actual = usuario
        self.usuario_actual_rol = rol
        self.actualizar_menu_lateral()
        # pantalla inicial según rol
        if rol == "Cliente":
            self.cambiar_pantalla("rol_cliente")
        else:
            self.cambiar_pantalla("clientes")
        self.notificar(f"Sesión iniciada correctamente - Rol: {rol}")

    def cerrar_sesion(self):
        self.usuario_actual = None
        self.usuario_actual_rol = None
        if self.menu_lateral:
            try:
                self.menu_lateral.destroy()
            except Exception:
                pass
            self.menu_lateral = None
        # limpiar main content
        for w in self.frame_contenido.winfo_children():
            w.destroy()
        self.cambiar_pantalla("Login")
        self.notificar("Sesión cerrada correctamente")


if __name__ == "__main__":
    root = tk.Tk()
    app = MainApp(root)
    root.mainloop()
