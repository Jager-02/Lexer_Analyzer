import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk

def on_option_change(*args):
    print(f"Opción seleccionada: {selected_option.get()}")

def upload_file():
    print("¡Archivo subido con éxito!")

def run_file():
    print("¡Archivo ejecutado con éxito!")

def load_image(filepath, size=(200, 200)):
    # Cargar la imagen y redimensionarla
    image = Image.open(filepath)
    image = image.resize(size)
    return ImageTk.PhotoImage(image)

def center_window(root, width=500, height=500):
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    x = (screen_width - width) // 2
    y = (screen_height - height) // 2
    root.geometry(f"{width}x{height}+{x}+{y}")

# Crear la ventana principal
root = tk.Tk()
root.title("Grafos Guatemala")
center_window(root, 800, 800)  # Centrar la ventana con tamaño 500x500
# Crear un Frame para contener los widgets
frame = ttk.Frame(root)
frame.place(relx=0.5, rely=0.5, anchor='center')  # Centramos el frame en la ventana

# Crear etiquetas de texto
label1 = ttk.Label(root, text="Grafos Guatemala - Proyecto 1")
label1.pack(pady=5)
label1.place(x=10, y=20)

# Crear un StringVar para rastrear la opción seleccionada
selected_option = tk.StringVar()
selected_option.set("Seleccione una opción")  # Valor predeterminado

# Crear un OptionMenu para desplegar opciones
options = ["Seleccione una opción","Reporte de Tokens", "Reporte de errores"]
option_menu = ttk.OptionMenu(root, selected_option, *options)
option_menu.pack(pady=5)
option_menu.place(x=10, y=350)

# Agregar un evento para cuando la opción cambie
selected_option.trace("w", on_option_change)

# Crear un botón y ponerlo en ubicación específica de la ventana
button_uploadFile = ttk.Button(root, text="Cargar Archivo", command=upload_file)
button_runFile = ttk.Button(root, text="Ejecutar Archivo", command=run_file) 
button_uploadFile.pack(pady=10)
button_runFile.pack(pady=10)
button_uploadFile.place(x=20, y=400)
button_runFile.place(x=20, y=450)
# Ruta de la imagen (cambia esto por la ruta a tu imagen)
image_path = "imagen.jpg"

# Cargar y redimensionar la imagen
photo = load_image(image_path, size=(600, 400))

# Crear un Label para mostrar la imagen
image_label = ttk.Label(root, image=photo)
image_label.image = photo  # Mantener una referencia para evitar que la imagen sea eliminada por el recolector de basura
image_label.pack(pady=10)
image_label.place(x=175, y=95)

# Iniciar el bucle principal de Tkinter
root.mainloop()
