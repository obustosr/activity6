import os
import tkinter as tk
from tkinter import ttk, messagebox


class ErrorAgenda(Exception):
    pass


class Agenda:
    def __init__(self, archivo="friendsContact.txt"):
        carpeta = os.path.dirname(os.path.abspath(__file__))
        self.archivo = os.path.join(carpeta, archivo)

    def leer(self):
        contactos = []
        if not os.path.exists(self.archivo):
            return contactos
        try:
            with open(self.archivo, "r", encoding="utf-8") as f:
                for linea in f:
                    partes = linea.strip().split("!")
                    if len(partes) == 2:
                        contactos.append((partes[0], partes[1]))
        except OSError:
            raise ErrorAgenda("No se pudo leer el archivo.")
        return contactos

    def guardar(self, contactos):
        try:
            with open(self.archivo, "w", encoding="utf-8") as f:
                for nombre, numero in contactos:
                    f.write(nombre + "!" + numero + "\n")
        except OSError:
            raise ErrorAgenda("No se pudo escribir en el archivo.")

    @staticmethod
    def validar(nombre, numero=None):
        if nombre == "":
            raise ErrorAgenda("Escriba el nombre del contacto.")
        if "!" in nombre:
            raise ErrorAgenda("El nombre no puede tener el carácter '!'.")
        if numero is not None:
            if numero == "":
                raise ErrorAgenda("Escriba el número del contacto.")
            if not numero.isdigit():
                raise ErrorAgenda("El número solo puede tener dígitos.")

    def buscar_posicion(self, contactos, nombre):
        for i in range(len(contactos)):
            if contactos[i][0].lower() == nombre.lower():
                return i
        return -1

    def existe(self, nombre):
        return self.buscar_posicion(self.leer(), nombre) != -1

    def crear(self, nombre, numero):
        self.validar(nombre, numero)
        contactos = self.leer()
        if self.buscar_posicion(contactos, nombre) != -1:
            raise ErrorAgenda("Ya existe un contacto con ese nombre.")
        for contacto in contactos:
            if contacto[1] == numero:
                raise ErrorAgenda("Ese número ya pertenece a otro contacto.")
        contactos.append((nombre, numero))
        self.guardar(contactos)

    def actualizar(self, nombre, numero):
        self.validar(nombre, numero)
        contactos = self.leer()
        posicion = self.buscar_posicion(contactos, nombre)
        if posicion == -1:
            raise ErrorAgenda("No existe un contacto con ese nombre.")
        for i in range(len(contactos)):
            if i != posicion and contactos[i][1] == numero:
                raise ErrorAgenda("Ese número ya pertenece a otro contacto.")
        contactos[posicion] = (contactos[posicion][0], numero)
        self.guardar(contactos)

    def borrar(self, nombre):
        self.validar(nombre)
        contactos = self.leer()
        posicion = self.buscar_posicion(contactos, nombre)
        if posicion == -1:
            raise ErrorAgenda("No existe un contacto con ese nombre.")
        contactos.pop(posicion)
        self.guardar(contactos)


class VentanaContactos(tk.Tk):
    def __init__(self):
        super().__init__()
        self.agenda = Agenda()
        self.filas = {}
        self.title("Contactos - CRUD")
        self.geometry("440x470")
        self.resizable(False, False)

        formulario = tk.LabelFrame(self, text="Datos del contacto", padx=10, pady=8)
        formulario.pack(fill="x", padx=12, pady=(12, 6))
        tk.Label(formulario, text="Nombre:").grid(row=0, column=0, sticky="e", pady=4)
        self.campo_nombre = tk.Entry(formulario, width=32)
        self.campo_nombre.grid(row=0, column=1, padx=6, pady=4)
        tk.Label(formulario, text="Número:").grid(row=1, column=0, sticky="e", pady=4)
        self.campo_numero = tk.Entry(formulario, width=32)
        self.campo_numero.grid(row=1, column=1, padx=6, pady=4)

        botones = tk.Frame(self)
        botones.pack(pady=6)
        tk.Button(botones, text="Create", width=9, command=self.crear).pack(side="left", padx=4)
        tk.Button(botones, text="Read", width=9, command=self.leer).pack(side="left", padx=4)
        tk.Button(botones, text="Update", width=9, command=self.actualizar).pack(side="left", padx=4)
        tk.Button(botones, text="Delete", width=9, command=self.borrar).pack(side="left", padx=4)

        lista = tk.LabelFrame(self, text="Lista de contactos")
        lista.pack(fill="both", expand=True, padx=12, pady=6)
        self.tabla = ttk.Treeview(lista, columns=("nombre", "numero"),
                                  show="headings", height=10)
        self.tabla.heading("nombre", text="Nombre")
        self.tabla.heading("numero", text="Número")
        self.tabla.column("nombre", width=200)
        self.tabla.column("numero", width=150)
        barra = ttk.Scrollbar(lista, orient="vertical", command=self.tabla.yview)
        self.tabla.configure(yscrollcommand=barra.set)
        self.tabla.pack(side="left", fill="both", expand=True, padx=(6, 0), pady=6)
        barra.pack(side="right", fill="y", pady=6)
        self.tabla.bind("<<TreeviewSelect>>", self.seleccionar)

        self.etiqueta_total = tk.Label(self, anchor="w")
        self.etiqueta_total.pack(fill="x", padx=14, pady=(0, 8))
        self.mostrar_contactos()

    def mostrar_contactos(self):
        self.tabla.delete(*self.tabla.get_children())
        self.filas = {}
        try:
            contactos = self.agenda.leer()
        except ErrorAgenda as error:
            messagebox.showerror("Error", str(error))
            return
        for i in range(len(contactos)):
            self.filas[str(i)] = contactos[i]
            self.tabla.insert("", tk.END, iid=str(i), values=contactos[i])
        self.etiqueta_total.config(text="Contactos registrados: " + str(len(contactos)))

    def limpiar_campos(self):
        self.campo_nombre.delete(0, tk.END)
        self.campo_numero.delete(0, tk.END)

    def seleccionar(self, evento):
        seleccion = self.tabla.selection()
        if len(seleccion) == 0:
            return
        nombre, numero = self.filas[seleccion[0]]
        self.limpiar_campos()
        self.campo_nombre.insert(0, nombre)
        self.campo_numero.insert(0, numero)

    def crear(self):
        nombre = self.campo_nombre.get().strip()
        numero = self.campo_numero.get().strip()
        try:
            self.agenda.crear(nombre, numero)
        except ErrorAgenda as error:
            messagebox.showerror("Error", str(error))
            return
        messagebox.showinfo("Create", "Contacto guardado.")
        self.limpiar_campos()
        self.mostrar_contactos()

    def leer(self):
        self.mostrar_contactos()
        if len(self.filas) == 0:
            messagebox.showinfo("Read", "Todavía no hay contactos guardados.")

    def actualizar(self):
        nombre = self.campo_nombre.get().strip()
        numero = self.campo_numero.get().strip()
        try:
            self.agenda.actualizar(nombre, numero)
        except ErrorAgenda as error:
            messagebox.showerror("Error", str(error))
            return
        messagebox.showinfo("Update", "Contacto actualizado.")
        self.limpiar_campos()
        self.mostrar_contactos()

    def borrar(self):
        nombre = self.campo_nombre.get().strip()
        try:
            Agenda.validar(nombre)
            if not self.agenda.existe(nombre):
                raise ErrorAgenda("No existe un contacto con ese nombre.")
            if not messagebox.askyesno("Delete", "¿Eliminar el contacto " + nombre + "?"):
                return
            self.agenda.borrar(nombre)
        except ErrorAgenda as error:
            messagebox.showerror("Error", str(error))
            return
        messagebox.showinfo("Delete", "Contacto eliminado.")
        self.limpiar_campos()
        self.mostrar_contactos()


if __name__ == "__main__":
    VentanaContactos().mainloop()
