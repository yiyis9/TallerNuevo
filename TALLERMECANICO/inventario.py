import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
from PIL import Image, ImageTk

class Inventario(tk.Frame):
    def __init__(self, parent, main_app, rol="Empleado"):
        super().__init__(parent, bg=main_app.config_color_fondo)
        self.main_app = main_app
        self.rol = rol

        self.grid(row=0, column=0, sticky="nsew")

        # ===========================
        # CONEXIÓN BD
        # ===========================
        self.conexion = sqlite3.connect("taller_mecanico.db")
        self.cursor = self.conexion.cursor()
        self.crear_tabla_inventario()

        # ===========================
        # TÍTULO
        # ===========================
        titulo_frame = tk.Frame(self, bg=main_app.config_color_fondo)
        titulo_frame.pack(pady=15)

        icono = main_app.iconos.get("Inventario")
        if icono:
            tk.Label(titulo_frame, image=icono, bg=main_app.config_color_fondo).pack(side="left", padx=8)

        tk.Label(
            titulo_frame,
            text="GESTIÓN DE INVENTARIO",
            font=("Arial", 18, "bold"),
            bg=main_app.config_color_fondo,
            fg=main_app.config_color_boton
        ).pack(side="left")

        # ===========================
        # CONTENEDOR PRINCIPAL
        # ===========================
        frame = tk.Frame(self, bg=main_app.config_color_secundario, bd=2, relief="ridge")
        frame.pack(fill="both", expand=True, padx=4, pady=10)
        for i in range(4):
            frame.grid_columnconfigure(i, weight=1)

        # ===========================
        # VARIABLES
        # ===========================
        self.nombre = tk.StringVar()
        self.categoria = tk.StringVar()
        self.precio = tk.DoubleVar()
        self.stock = tk.IntVar()
        self.descripcion = tk.StringVar()
        self.imagen_path = None  # Guardará la ruta de la imagen

        # ===========================
        # CAMPOS
        # ===========================
        campos = [
            ("Nombre:", self.nombre),
            ("Categoría:", self.categoria),
            ("Precio ($):", self.precio),
            ("Stock:", self.stock),
            ("Descripción:", self.descripcion)
        ]

        for i, (texto, var) in enumerate(campos):
            tk.Label(frame, text=texto, font=("Arial", 11),
                     bg=main_app.config_color_secundario, fg=main_app.config_color_texto).grid(row=i, column=0, padx=10, pady=8, sticky="w")
            width = 50 if texto == "Descripción:" else 25
            tk.Entry(frame, textvariable=var, font=("Arial", 11), width=width).grid(row=i, column=1, padx=10, pady=8, columnspan=3, sticky="w")

        # ===========================
        # BOTÓN SUBIR IMAGEN
        # ===========================
        tk.Button(frame, text="Seleccionar Imagen", font=("Arial", 11, "bold"),
                  bg=main_app.config_color_boton, fg="white", width=20,
                  command=self.seleccionar_imagen).grid(row=5, column=0, columnspan=4, pady=5)

        # Label para mostrar vista previa de la imagen
        self.label_imagen = tk.Label(frame, bg=main_app.config_color_secundario)
        self.label_imagen.grid(row=6, column=0, columnspan=4, pady=5)

        # ===========================
        # BOTONES CRUD
        # ===========================
        boton_frame = tk.Frame(frame, bg=main_app.config_color_secundario)
        boton_frame.grid(row=7, column=0, columnspan=4, pady=10)

        botones = [
            ("Guardar", self.guardar_producto, main_app.config_color_boton),
            ("Actualizar", self.actualizar_producto, main_app.config_color_boton),
            ("Eliminar", self.eliminar_producto, "#E74C3C"),
            ("Limpiar", self.limpiar_campos, main_app.config_color_boton),
        ]

        for texto, comando, color in botones:
            tk.Button(
                boton_frame,
                text=texto,
                font=("Arial", 12, "bold"),
                bg=color,
                fg="white",
                width=12,
                command=comando
            ).pack(side="left", padx=10)

        # ===========================
        # TABLA
        # ===========================
        columnas = ("ID", "Nombre", "Categoría", "Precio", "Stock", "Descripción", "Imagen")
        self.tabla = ttk.Treeview(frame, columns=columnas, show="headings", height=12)
        for col in columnas:
            self.tabla.heading(col, text=col)
            self.tabla.column(col, width=120 if col not in ["Descripción", "Imagen"] else 200)
        self.tabla.grid(row=8, column=0, columnspan=4, pady=15, padx=10, sticky="nsew")
        frame.grid_rowconfigure(8, weight=1)
        self.tabla.bind("<ButtonRelease-1>", self.seleccionar_producto)

        # Cargar tabla
        self.cargar_productos()

    # ===========================
    # BD
    # ===========================
    def crear_tabla_inventario(self):
        # Crear tabla si no existe
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS inventario (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            categoria TEXT,
            precio REAL,
            stock INTEGER,
            descripcion TEXT
        )
        """)
        self.conexion.commit()

        # Agregar columna imagen si no existe
        try:
            self.cursor.execute("ALTER TABLE inventario ADD COLUMN imagen TEXT")
            self.conexion.commit()
        except sqlite3.OperationalError:
            # La columna ya existe
            pass

    # ===========================
    # FUNCIONES
    # ===========================
    def seleccionar_imagen(self):
        archivo = filedialog.askopenfilename(title="Selecciona una imagen",
                                             filetypes=[("Image files", "*.png;*.jpg;*.jpeg;*.gif")])
        if archivo:
            self.imagen_path = archivo
            img = Image.open(archivo)
            img.thumbnail((200, 200))
            self.img_tk = ImageTk.PhotoImage(img)
            self.label_imagen.config(image=self.img_tk)

    def guardar_producto(self):
        if not self.nombre.get():
            messagebox.showwarning("Campos obligatorios", "Nombre requerido")
            return
        self.cursor.execute("""
        INSERT INTO inventario (nombre, categoria, precio, stock, descripcion, imagen)
        VALUES (?, ?, ?, ?, ?, ?)
        """, (self.nombre.get(), self.categoria.get(), self.precio.get(), self.stock.get(),
              self.descripcion.get(), self.imagen_path))
        self.conexion.commit()
        self.cargar_productos()
        self.limpiar_campos()

    def cargar_productos(self):
        for row in self.tabla.get_children():
            self.tabla.delete(row)
        self.cursor.execute("SELECT * FROM inventario")
        for prod in self.cursor.fetchall():
            # Mostrar solo texto en la tabla; la imagen se ve al seleccionar
            valores = list(prod)
            if not valores[6]:  # Si no hay imagen
                valores[6] = "Sin Imagen"
            self.tabla.insert("", "end", values=valores)

    def seleccionar_producto(self, event):
        fila = self.tabla.focus()
        if fila:
            datos = self.tabla.item(fila)["values"]
            self.nombre.set(datos[1])
            self.categoria.set(datos[2])
            self.precio.set(datos[3])
            self.stock.set(datos[4])
            self.descripcion.set(datos[5])
            self.imagen_path = datos[6] if datos[6] != "Sin Imagen" else None

            if self.imagen_path:
                try:
                    img = Image.open(self.imagen_path)
                    img.thumbnail((200, 200))
                    self.img_tk = ImageTk.PhotoImage(img)
                    self.label_imagen.config(image=self.img_tk)
                except Exception:
                    self.label_imagen.config(image="")
            else:
                self.label_imagen.config(image="")

    def actualizar_producto(self):
        fila = self.tabla.focus()
        if not fila:
            messagebox.showwarning("Selecciona un producto", "Debes seleccionar un producto")
            return
        id_prod = self.tabla.item(fila)["values"][0]
        self.cursor.execute("""
        UPDATE inventario
        SET nombre=?, categoria=?, precio=?, stock=?, descripcion=?, imagen=?
        WHERE id=?
        """, (self.nombre.get(), self.categoria.get(), self.precio.get(), self.stock.get(),
              self.descripcion.get(), self.imagen_path, id_prod))
        self.conexion.commit()
        self.cargar_productos()
        self.limpiar_campos()

    def eliminar_producto(self):
        fila = self.tabla.focus()
        if not fila:
            messagebox.showwarning("Selecciona un producto", "Debes seleccionar un producto")
            return
        id_prod = self.tabla.item(fila)["values"][0]
        confirm = messagebox.askyesno("Eliminar", "¿Deseas eliminar este producto?")
        if confirm:
            self.cursor.execute("DELETE FROM inventario WHERE id=?", (id_prod,))
            self.conexion.commit()
            self.cargar_productos()
            self.limpiar_campos()

    def limpiar_campos(self):
        self.nombre.set("")
        self.categoria.set("")
        self.precio.set(0)
        self.stock.set(0)
        self.descripcion.set("")
        self.imagen_path = None
        self.label_imagen.config(image="")

