import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

class Facturacion(tk.Frame):
    def __init__(self, parent, rol="Empleado", usuario=None):
        super().__init__(parent)
        self.rol = rol
        self.usuario = usuario  # Nombre del usuario actual
        self.pack(fill="both", expand=True)

        # --- COLORES ---
        self.color_fondo = "#1C2833"
        self.color_secundario = "#212F3D"
        self.color_boton = "#1ABC9C"
        self.color_texto = "white"
        self.tamano_fuente = 12
        self.config(bg=self.color_fondo)

        # --- CONEXIÓN A BASE DE DATOS ---
        self.conexion = sqlite3.connect("taller_mecanico.db")
        self.cursor = self.conexion.cursor()
        self.crear_tabla()

        # --- TITULO ---
        self.titulo_label = tk.Label(
            self,
            text="FACTURACIÓN DE SERVICIOS",
            font=("Arial", 18, "bold"),
            bg=self.color_fondo,
            fg=self.color_boton
        )
        self.titulo_label.pack(pady=15)

        # --- FRAME PRINCIPAL ---
        self.frame = tk.Frame(self, bg=self.color_secundario, bd=2, relief="ridge")
        self.frame.pack(fill="both", expand=True, padx=20, pady=10)

        # --- VARIABLES ---
        self.id_orden = tk.StringVar()
        self.cliente = tk.StringVar(value=self.usuario if self.usuario else "")
        self.total = tk.StringVar()
        self.metodo_pago = tk.StringVar(value="Efectivo")

        # --- FORMULARIO ---
        campos_info = [
            ("ID Orden:", self.id_orden),
            ("Cliente:", self.cliente),
            ("Total a Pagar ($):", self.total)
        ]
        for i, (texto, var) in enumerate(campos_info):
            lbl = tk.Label(self.frame, text=texto, font=("Arial", self.tamano_fuente, "bold"),
                           bg=self.color_secundario, fg=self.color_texto)
            lbl.grid(row=i, column=0, padx=10, pady=10, sticky="w")
            ent = tk.Entry(self.frame, textvariable=var, font=("Arial", self.tamano_fuente),
                           width=30, bg="#566573", fg="white", insertbackground="white", relief="flat")
            ent.grid(row=i, column=1, padx=10, pady=10)
            if self.rol == "Cliente" and texto == "Cliente:":
                ent.config(state="readonly")

        # --- MÉTODO DE PAGO ---
        tk.Label(self.frame, text="Método de Pago:", font=("Arial", self.tamano_fuente, "bold"),
                 bg=self.color_secundario, fg=self.color_texto).grid(row=3, column=0, padx=10, pady=10, sticky="w")
        self.combo_metodo = ttk.Combobox(self.frame, textvariable=self.metodo_pago,
                                         values=["Efectivo", "Tarjeta", "Transferencia"],
                                         state="readonly", width=28)
        self.combo_metodo.grid(row=3, column=1, padx=10, pady=10)
        self.combo_metodo.current(0)

        # --- BOTONES ---
        self.boton_frame = tk.Frame(self.frame, bg=self.color_secundario)
        self.boton_frame.grid(row=4, column=0, columnspan=2, pady=15)
        botones_info = [
            ("Registrar Factura", self.registrar_factura, self.color_boton),
            ("Mostrar Facturas", self.mostrar_facturas, "#117A65"),
            ("🖨️ Imprimir Factura", self.imprimir_factura, "#F39C12")
        ]
        self.botones = []
        for texto, comando, color in botones_info:
            btn = tk.Button(self.boton_frame, text=texto, font=("Arial", self.tamano_fuente, "bold"),
                            bg=color, fg="white", width=18, cursor="hand2", relief="flat", command=comando)
            btn.pack(side="left", padx=10)
            self.botones.append(btn)
        if self.rol == "Cliente":
            self.botones[1].config(command=self.mostrar_facturas_cliente)

        # --- TABLA ---
        columnas = ("id", "orden", "cliente", "total", "pago")
        self.tabla = ttk.Treeview(self.frame, columns=columnas, show="headings", height=10)
        self.tabla.grid(row=5, column=0, columnspan=4, padx=20, pady=15, sticky="nsew")
        for col, texto in zip(columnas, ["ID", "ID Orden", "Cliente", "Total ($)", "Método de Pago"]):
            self.tabla.heading(col, text=texto)
            self.tabla.column(col, width=150, anchor="center")
        self.estilo_treeview()
        self.mostrar_facturas()
        self.frame.rowconfigure(5, weight=1)
        self.frame.columnconfigure(1, weight=1)

    # ================= ESTILO TREEVIEW =================
    def estilo_treeview(self):
        estilo = ttk.Style()
        estilo.configure("Treeview",
                         background=self.color_fondo,
                         foreground=self.color_texto,
                         rowheight=25,
                         fieldbackground=self.color_fondo,
                         font=("Arial", self.tamano_fuente))
        estilo.configure("Treeview.Heading",
                         background=self.color_boton,
                         foreground=self.color_fondo,
                         font=("Arial", self.tamano_fuente, "bold"))
        estilo.map("Treeview", background=[("selected", "#117A65")])

    # ---------------- FUNCIONES BD ----------------
    def crear_tabla(self):
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS facturas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                id_orden TEXT,
                cliente TEXT,
                total REAL,
                metodo_pago TEXT
            )
        """)
        self.conexion.commit()

    def registrar_factura(self):
        if not self.id_orden.get() or not self.cliente.get() or not self.total.get():
            messagebox.showerror("Error", "Todos los campos son obligatorios")
            return
        try:
            self.cursor.execute("""
                INSERT INTO facturas (id_orden, cliente, total, metodo_pago)
                VALUES (?, ?, ?, ?)
            """, (self.id_orden.get(), self.cliente.get(), float(self.total.get()), self.metodo_pago.get()))
            self.conexion.commit()
            messagebox.showinfo("Éxito", "Factura registrada correctamente")
            self.mostrar_facturas() if self.rol == "Empleado" else self.mostrar_facturas_cliente()
            self.limpiar_campos()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo registrar la factura: {e}")

    def mostrar_facturas(self):
        for fila in self.tabla.get_children():
            self.tabla.delete(fila)
        self.cursor.execute("SELECT * FROM facturas")
        for fila in self.cursor.fetchall():
            self.tabla.insert("", "end", values=fila)

    def mostrar_facturas_cliente(self):
        for fila in self.tabla.get_children():
            self.tabla.delete(fila)
        self.cursor.execute("SELECT * FROM facturas WHERE cliente=?", (self.usuario,))
        for fila in self.cursor.fetchall():
            self.tabla.insert("", "end", values=fila)

    def limpiar_campos(self):
        self.id_orden.set("")
        self.total.set("")
        self.metodo_pago.set("Efectivo")
        if self.rol != "Cliente":
            self.cliente.set("")

    # ---------------- BOTÓN IMPRIMIR ----------------
    def imprimir_factura(self):
        seleccion = self.tabla.selection()
        if not seleccion:
            messagebox.showwarning("Aviso", "Selecciona una factura de la tabla")
            return
        datos = self.tabla.item(seleccion)["values"]
        ventana_impresion = tk.Toplevel(self)
        ventana_impresion.title(f"Factura ID {datos[0]}")
        ventana_impresion.geometry("400x300")
        ventana_impresion.config(bg="#F2F4F4")
        tk.Label(ventana_impresion, text="FACTURA DE SERVICIO", font=("Arial", 16, "bold"),
                 bg="#F2F4F4").pack(pady=10)
        etiquetas = ["ID Factura:", "ID Orden:", "Cliente:", "Total ($):", "Método de Pago:"]
        for etiqueta, valor in zip(etiquetas, datos):
            tk.Label(ventana_impresion, text=f"{etiqueta} {valor}", font=("Arial", 12),
                     bg="#F2F4F4").pack(anchor="w", padx=20, pady=5)
        tk.Button(ventana_impresion, text="Imprimir", font=("Arial", 12, "bold"),
                  bg="#117A65", fg="white", width=15,
                  command=lambda: messagebox.showinfo("Imprimir", "Se envió a imprimir")).pack(pady=20)
