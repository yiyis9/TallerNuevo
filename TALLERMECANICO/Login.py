import tkinter as tk
from tkinter import messagebox, ttk, simpledialog
from PIL import Image, ImageTk, ImageDraw
import sqlite3
import smtplib
from email.message import EmailMessage
import re
import os

# -------------------- LOGIN --------------------
class Login(tk.Frame):
    def __init__(self, parent, main_app, conexion=None, cursor=None):
        super().__init__(parent)
        self.main_app = main_app

        # Colores
        color_fondo = getattr(main_app, "config_color_fondo", "#1C2833")
        color_boton = getattr(main_app, "config_color_boton", "#1ABC9C")
        color_texto = getattr(main_app, "config_color_texto", "white")
        color_secundario = getattr(main_app, "config_color_secundario", "#212F3D")
        self.configure(bg=color_fondo)

        # Conexión a DB
        try:
            if conexion and cursor:
                self.conexion = conexion
                self.cursor = cursor
            else:
                self.conexion = sqlite3.connect("taller_mecanico.db")
                self.cursor = self.conexion.cursor()
            # Verificar tablas
            self.cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
            tablas = self.cursor.fetchall()
            print("✅ Conexión a la base de datos exitosa")
        except sqlite3.Error as e:
            messagebox.showerror("Error DB", f"No se pudo conectar a la base de datos:\n{e}")
            return

        self.crear_tabla_usuarios()

        # Título
        tk.Label(self, text="Taller Mecánico", font=("Arial", 22, "bold"),
                 bg=color_fondo, fg=color_boton).pack(pady=20)

        # Logo
        try:
            imagen = Image.open("imagenes/iconoTOq.png").resize((120, 120))
            mascara = Image.new("L", (120, 120), 0)
            draw = ImageDraw.Draw(mascara)
            draw.ellipse((0, 0, 120, 120), fill=255)
            imagen.putalpha(mascara)
            self.logo = ImageTk.PhotoImage(imagen)
            tk.Label(self, image=self.logo, bg=color_fondo).pack(pady=5)
        except Exception:
            tk.Label(self, text="(Logo no disponible)", bg=color_fondo, fg=color_texto).pack(pady=10)

        # Frame login
        frame = tk.Frame(self, bg=color_secundario, bd=3, relief="ridge")
        frame.pack(padx=40, pady=20)

        tk.Label(frame, text="Usuario:", font=("Arial", 12, "bold"),
                 bg=color_secundario, fg=color_texto).pack(pady=(15,5))
        self.usuario_entry = tk.Entry(frame, font=("Arial", 12), width=25)
        self.usuario_entry.pack(pady=5)

        tk.Label(frame, text="Contraseña:", font=("Arial", 12, "bold"),
                 bg=color_secundario, fg=color_texto).pack(pady=(10,5))
        self.contra_entry = tk.Entry(frame, font=("Arial", 12), show="*", width=25)
        self.contra_entry.pack(pady=5)

        tk.Button(frame, text="Iniciar Sesión", font=("Arial",12,"bold"),
                  bg=color_boton, fg=color_fondo, command=self.verificar_login,
                  width=20).pack(pady=15)

        tk.Button(frame, text="Registrar nuevo usuario", font=("Arial",10,"bold"),
                  bg="#5DADE2", fg="white", command=self.abrir_registro, width=25).pack(pady=(0,5))

        tk.Button(frame, text="¿Olvidaste tu contraseña?", font=("Arial",10,"bold"),
                  bg="#E67E22", fg="white", command=self.olvido_contrasena, width=25).pack(pady=(0,10))

    # Crear tabla usuarios y admin por defecto
    def crear_tabla_usuarios(self):
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                usuario TEXT UNIQUE,
                contrasena TEXT,
                correo TEXT UNIQUE,
                rol TEXT CHECK(rol IN ('Cliente','Empleado','Admin'))
            )
        ''')
        self.conexion.commit()

        # Usuario Admin por defecto
        self.cursor.execute("SELECT * FROM usuarios WHERE usuario='iris'")
        if not self.cursor.fetchone():
            self.cursor.execute(
                "INSERT INTO usuarios (usuario, contrasena, correo, rol) VALUES (?, ?, ?, ?)",
                ("iris", "1234", "iris@taller.com", "Admin")
            )
            self.conexion.commit()

    def verificar_login(self):
        usuario = self.usuario_entry.get().strip()
        contrasena = self.contra_entry.get().strip()
        if not usuario or not contrasena:
            messagebox.showwarning("Campos vacíos", "Complete todos los campos")
            return
        try:
            self.cursor.execute("SELECT rol FROM usuarios WHERE usuario=? AND contrasena=?", (usuario, contrasena))
            resultado = self.cursor.fetchone()
        except sqlite3.Error as e:
            messagebox.showerror("Error DB", f"No se pudo consultar la base de datos:\n{e}")
            return

        if resultado:
            rol = resultado[0]
            messagebox.showinfo("Bienvenido", f"Acceso concedido: {usuario} ({rol})")
            self.main_app.iniciar_sesion(usuario, rol)
        else:
            messagebox.showerror("Error","Usuario o contraseña incorrectos")

    def abrir_registro(self):
        ventana_registro = tk.Toplevel(self)
        RegistroUsuario(ventana_registro, self)

    def olvido_contrasena(self):
        correo = simpledialog.askstring("Recuperar contraseña", "Ingrese su correo:")
        if correo:
            self.cursor.execute("SELECT contrasena, usuario FROM usuarios WHERE correo=?", (correo,))
            resultado = self.cursor.fetchone()
            if resultado:
                contrasena, usuario = resultado
                self.enviar_correo(correo, "Recuperación de contraseña - Taller Mecánico",
                                    f"Hola {usuario},\n\nTu contraseña es: {contrasena}\n\nGracias.")
            else:
                messagebox.showerror("Error", "Correo no registrado")

    def enviar_correo(self, correo_destino, asunto, contenido):
        try:
            EMAIL_ADDRESS = os.environ.get("EMAIL_ADDRESS")  # Tu correo real
            EMAIL_PASSWORD = os.environ.get("EMAIL_PASSWORD")  # Contraseña de aplicación

            if not EMAIL_ADDRESS or not EMAIL_PASSWORD:
                messagebox.showerror("Error", "No se configuró correo o contraseña de aplicación")
                return

            mensaje = EmailMessage()
            mensaje['Subject'] = asunto
            mensaje['From'] = EMAIL_ADDRESS
            mensaje['To'] = correo_destino
            mensaje.set_content(contenido)

            with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
                smtp.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
                smtp.send_message(mensaje)

            messagebox.showinfo("Correo enviado", f"Correo enviado a {correo_destino}")
        except Exception as e:
            messagebox.showerror("Error al enviar correo", f"No se pudo enviar el correo:\n{e}")

# -------------------- REGISTRO --------------------
class RegistroUsuario:
    def __init__(self, root, login_window):
        self.root = root
        self.login_window = login_window
        self.root.title("Registrar Usuario")
        self.root.geometry("400x450")
        self.root.resizable(False, False)

        main_app = getattr(login_window, "main_app", None)
        color_fondo = getattr(main_app, "config_color_fondo", "#1C2833")
        color_boton = getattr(main_app, "config_color_boton", "#1ABC9C")
        color_texto = getattr(main_app, "config_color_texto", "white")
        self.root.config(bg=color_fondo)

        tk.Label(self.root, text="Registro de nuevo usuario",
                 font=("Arial",16,"bold"), bg=color_fondo, fg=color_boton).pack(pady=10)

        tk.Label(self.root, text="Usuario:", font=("Arial",12,"bold"), bg=color_fondo, fg=color_texto).pack()
        self.usuario_entry = tk.Entry(self.root, font=("Arial",12), width=30)
        self.usuario_entry.pack(pady=5)

        tk.Label(self.root, text="Correo:", font=("Arial",12,"bold"), bg=color_fondo, fg=color_texto).pack()
        self.correo_entry = tk.Entry(self.root, font=("Arial",12), width=30)
        self.correo_entry.pack(pady=5)

        tk.Label(self.root, text="Contraseña:", font=("Arial",12,"bold"), bg=color_fondo, fg=color_texto).pack()
        self.contra_entry = tk.Entry(self.root, font=("Arial",12), show="*", width=30)
        self.contra_entry.pack(pady=5)

        tk.Label(self.root, text="Confirmar Contraseña:", font=("Arial",12,"bold"), bg=color_fondo, fg=color_texto).pack()
        self.confirm_entry = tk.Entry(self.root, font=("Arial",12), show="*", width=30)
        self.confirm_entry.pack(pady=5)

        tk.Label(self.root, text="Rol:", font=("Arial",12,"bold"), bg=color_fondo, fg=color_texto).pack()
        self.rol_combo = ttk.Combobox(self.root, values=["Cliente","Empleado","Admin"], state="readonly", width=28)
        self.rol_combo.pack(pady=5)
        self.rol_combo.current(0)

        tk.Button(self.root, text="Registrar", bg=color_boton, fg="white",
                  font=("Arial",12,"bold"), command=self.registrar_usuario, width=20).pack(pady=15)

    def validar_correo(self, correo):
        patron = r'^[\w\.-]+@[\w\.-]+\.\w+$'
        return re.match(patron, correo) is not None

    def registrar_usuario(self):
        usuario = self.usuario_entry.get().strip()
        correo = self.correo_entry.get().strip()
        contrasena = self.contra_entry.get()
        confirm = self.confirm_entry.get()
        rol = self.rol_combo.get()

        if not usuario or not correo or not contrasena or not confirm:
            messagebox.showwarning("Campos vacíos", "Complete todos los campos")
            return

        if not self.validar_correo(correo):
            messagebox.showerror("Error", "Ingrese un correo válido")
            return

        if contrasena != confirm:
            messagebox.showerror("Error", "Las contraseñas no coinciden")
            return

        try:
            self.login_window.cursor.execute(
                "INSERT INTO usuarios (usuario, contrasena, correo, rol) VALUES (?, ?, ?, ?)",
                (usuario, contrasena, correo, rol)
            )
            self.login_window.conexion.commit()

            # Enviar correo de confirmación
            self.login_window.enviar_correo(
                correo,
                "Confirmación de registro - Taller Mecánico",
                f"Hola {usuario},\n\nTu registro en el sistema Taller Mecánico se ha completado con éxito.\n\n¡Gracias!"
            )
            messagebox.showinfo("Registro exitoso", f"Usuario registrado como {rol}")
            self.root.destroy()
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Usuario o correo ya registrado")
