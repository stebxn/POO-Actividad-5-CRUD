import tkinter as tk
from tkinter import messagebox
from tkinter import ttk
import os

# --- CAPA DE LÓGICA (BACKEND) ---
class GestorContactos:
    def __init__(self):
        self.archivo = "friendsContact.txt"
        if not os.path.exists(self.archivo):
            with open(self.archivo, 'w') as f:
                pass

    def existe_contacto(self, nombre_buscado):
        try:
            with open(self.archivo, 'r') as f:
                for linea in f:
                    partes = linea.strip().split('!')
                    if len(partes) == 2 and partes[0].lower() == nombre_buscado.lower():
                        return True
            return False
        except FileNotFoundError:
            return False

    def create(self, nombre, numero):
        if not nombre or not numero:
            return False, "Los campos no pueden estar vacíos."
        
        if not numero.isdigit():
            return False, "El campo 'Número' solo acepta dígitos (0-9)."

        if self.existe_contacto(nombre):
            return False, f"Error: El contacto '{nombre}' ya existe."

        try:
            with open(self.archivo, 'a') as f:
                f.write(f"{nombre}!{numero}\n")
            return True, "Contacto guardado exitosamente."
        except Exception as e:
            return False, f"Error crítico: {e}"

    def read(self):
        lista_contactos = []
        if not os.path.exists(self.archivo):
            return lista_contactos

        try:
            with open(self.archivo, 'r') as f:
                lineas = f.readlines()
                for linea in lineas:
                    linea = linea.strip()
                    if "!" in linea:
                        partes = linea.split("!")
                        if len(partes) == 2:
                            lista_contactos.append((partes[0], partes[1]))
            return lista_contactos
        except Exception:
            return []

    def update(self, nombre_buscado, nuevo_numero):
        if not nuevo_numero.isdigit():
             return False, "El nuevo número debe contener solo dígitos."

        import os
        archivo_temp = self.archivo + ".tmp"
        encontrado = False
        
        try:
            with open(self.archivo, 'r') as f_lectura, open(archivo_temp, 'w') as f_escritura:
                for linea in f_lectura:
                    partes = linea.strip().split('!')
                    if len(partes) == 2 and partes[0].lower() == nombre_buscado.lower():
                        f_escritura.write(f"{partes[0]}!{nuevo_numero}\n")
                        encontrado = True
                    else:
                        f_escritura.write(linea)
            
            os.remove(self.archivo)
            os.rename(archivo_temp, self.archivo)
            
            if encontrado:
                return True, "Contacto actualizado correctamente."
            else:
                return False, "No se encontró ese nombre para actualizar."
        except Exception as e:
            return False, str(e)

    def delete(self, nombre_a_borrar):
        import os
        archivo_temp = self.archivo + ".tmp"
        encontrado = False
        
        try:
            with open(self.archivo, 'r') as f_lectura, open(archivo_temp, 'w') as f_escritura:
                for linea in f_lectura:
                    partes = linea.strip().split('!')
                    if len(partes) == 2 and partes[0].lower() == nombre_a_borrar.lower():
                        encontrado = True 
                    else:
                        f_escritura.write(linea)
            
            os.remove(self.archivo)
            os.rename(archivo_temp, self.archivo)
            
            if encontrado:
                return True, "Contacto eliminado correctamente."
            else:
                return False, "No se encontró el contacto para eliminar."
        except Exception as e:
            return False, str(e)


# --- CAPA DE INTERFAZ GRÁFICA (FRONTEND) ---
class InterfazApp:
    def __init__(self, root):
        self.gestor = GestorContactos()
        self.root = root
        self.root.title("Gestión de Contactos - POO Actividad 5")
        self.root.geometry("600x500")

        style = ttk.Style()
        style.theme_use("clam")

        frame_form = tk.Frame(root, pady=15)
        frame_form.pack()

        tk.Label(frame_form, text="Nombre:", font=("Arial", 10, "bold")).grid(row=0, column=0, padx=5)
        self.entry_nombre = tk.Entry(frame_form, width=20)
        self.entry_nombre.grid(row=0, column=1, padx=5)

        tk.Label(frame_form, text="Número:", font=("Arial", 10, "bold")).grid(row=0, column=2, padx=5)
        self.entry_numero = tk.Entry(frame_form, width=20)
        self.entry_numero.grid(row=0, column=3, padx=5)

        frame_botones = tk.Frame(root, pady=10)
        frame_botones.pack()

        btn_config = {'width': 12, 'font': ('Arial', 9, 'bold')}
        
        tk.Button(frame_botones, text="Crear", bg="#a8e6cf", command=self.crear, **btn_config).grid(row=0, column=0, padx=5)
        tk.Button(frame_botones, text="Leer", bg="#dcedc1", command=self.boton_leer_click, **btn_config).grid(row=0, column=1, padx=5)
        tk.Button(frame_botones, text="Actualizar", bg="#ffd3b6", command=self.actualizar, **btn_config).grid(row=0, column=2, padx=5)
        tk.Button(frame_botones, text="Eliminar", bg="#ff8b94", command=self.eliminar, **btn_config).grid(row=0, column=3, padx=5)

        self.lbl_estado = tk.Label(root, text="Listo.", fg="gray", font=("Arial", 8))
        self.lbl_estado.pack()

        frame_tabla = tk.Frame(root, padx=20, pady=10)
        frame_tabla.pack(fill=tk.BOTH, expand=True)

        columns = ("nombre", "numero")
        self.tabla = ttk.Treeview(frame_tabla, columns=columns, show="headings", height=8)
        self.tabla.heading("nombre", text="Nombre del Amigo")
        self.tabla.heading("numero", text="Número de Teléfono")
        self.tabla.column("nombre", width=200, anchor="center")
        self.tabla.column("numero", width=200, anchor="center")
        
        self.tabla.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(frame_tabla, orient=tk.VERTICAL, command=self.tabla.yview)
        self.tabla.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.tabla.bind("<ButtonRelease-1>", self.seleccionar_fila)

        self.cargar_datos_en_tabla()

    def cargar_datos_en_tabla(self):
        for item in self.tabla.get_children():
            self.tabla.delete(item)
        contactos = self.gestor.read()
        for nombre, numero in contactos:
            self.tabla.insert("", tk.END, values=(nombre, numero))

    def boton_leer_click(self):
        self.cargar_datos_en_tabla()
        self.lbl_estado.config(text="Datos recargados correctamente.", fg="blue")

    def crear(self):
        nom = self.entry_nombre.get().strip()
        num = self.entry_numero.get().strip()
        exito, msg = self.gestor.create(nom, num)
        if exito:
            messagebox.showinfo("Éxito", msg)
            self.limpiar_campos()
            self.cargar_datos_en_tabla()
            self.lbl_estado.config(text="Contacto creado.", fg="green")
        else:
            messagebox.showerror("Error", msg)
            self.lbl_estado.config(text="Error al crear.", fg="red")

    def actualizar(self):
        nom = self.entry_nombre.get().strip()
        num = self.entry_numero.get().strip()
        if not nom:
            messagebox.showwarning("Atención", "Escribe el nombre del contacto a actualizar.")
            return
            
        exito, msg = self.gestor.update(nom, num)
        if exito:
            messagebox.showinfo("Éxito", msg)
            self.cargar_datos_en_tabla()
            self.lbl_estado.config(text="Contacto actualizado.", fg="green")
        else:
            messagebox.showerror("Error", msg)

    def eliminar(self):
        nom = self.entry_nombre.get().strip()
        if not nom:
            messagebox.showwarning("Atención", "Escribe el nombre del contacto a eliminar.")
            return
            
        if messagebox.askyesno("Confirmar", f"¿Seguro que deseas eliminar a {nom}?"):
            exito, msg = self.gestor.delete(nom)
            if exito:
                messagebox.showinfo("Éxito", msg)
                self.limpiar_campos()
                self.cargar_datos_en_tabla()
                self.lbl_estado.config(text="Contacto eliminado.", fg="green")
            else:
                messagebox.showerror("Error", msg)

    def seleccionar_fila(self, event):
        seleccion = self.tabla.selection()
        if seleccion:
            item = self.tabla.item(seleccion[0])
            valores = item['values']
            self.limpiar_campos()
            self.entry_nombre.insert(0, valores[0])
            self.entry_numero.insert(0, valores[1])

    def limpiar_campos(self):
        self.entry_nombre.delete(0, tk.END)
        self.entry_numero.delete(0, tk.END)

if __name__ == "__main__":
    root = tk.Tk()
    app = InterfazApp(root)
    root.mainloop()