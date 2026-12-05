import tkinter as tk


def saludar():
  etiqueta.config(text=f"¡Hola, {entrada.get()}!")


ventana = tk.Tk()
ventana.title("Mi primera interfaz")
ventana.geometry("300x150")

entrada = tk.Entry(ventana)
entrada.pack(pady=10)

boton = tk.Button(ventana, text="Saludar", command=saludar)
boton.pack()

etiqueta = tk.Label(ventana, text="")
etiqueta.pack(pady=10)

ventana.mainloop()
