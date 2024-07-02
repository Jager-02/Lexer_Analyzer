import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
from AnalizadorLexico import AnalizadorLexico
from AnalizadorSintactico import AnalizadorSintactico

# Variable global para almacenar la ruta del archivo actual
archivo_actual = None
analizador_lexico = AnalizadorLexico()

# Función para cargar archivo
def cargar_archivo():
    global archivo_actual
    archivo = filedialog.askopenfilename(filetypes=[("Archivos LFP", "*.lfp")])
    if archivo:
        try:
            with open(archivo, 'r', encoding='utf-8') as file:
                contenido = file.read()
                codigo_editor.delete('1.0', tk.END)
                codigo_editor.insert(tk.INSERT, contenido)
            archivo_actual = archivo
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir el archivo: {e}")

# Función para guardar archivo
def guardar_archivo():
    global archivo_actual
    if archivo_actual:
        try:
            with open(archivo_actual, 'w', encoding='utf-8') as file:
                contenido = codigo_editor.get('1.0', tk.END)
                file.write(contenido)
            messagebox.showinfo("Guardar Archivo", "Archivo guardado correctamente.")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar el archivo: {e}")
    else:
        guardar_como()

# Función para guardar como
def guardar_como():
    global archivo_actual
    archivo = filedialog.asksaveasfilename(defaultextension=".lfp", filetypes=[("Archivos LFP", "*.lfp")])
    if archivo:
        try:
            with open(archivo, 'w', encoding='utf-8') as file:
                contenido = codigo_editor.get('1.0', tk.END)
                file.write(contenido)
            archivo_actual = archivo
            messagebox.showinfo("Guardar Archivo", "Archivo guardado correctamente.")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar el archivo: {e}")

# Función para ejecutar el analizador léxico y sintáctico
def ejecutar_codigo():
    codigo = codigo_editor.get('1.0', tk.END)
    tokens, errores_lexicos = analizador_lexico.analizar(codigo)

    if errores_lexicos:
        mensaje_errores = "\n".join([f"{error.descripcion} en línea {error.linea}, columna {error.columna}" for error in errores_lexicos])
        messagebox.showerror("Errores Léxicos", mensaje_errores)
    else:
        analizador_sintactico = AnalizadorSintactico(tokens)
        analizador_sintactico.analizar()
        errores_sintacticos = analizador_sintactico.errores

        if errores_sintacticos:
            mensaje_errores = "\n".join([f"{error[1]} en línea {error[0].linea}, columna {error[0].columna}, se esperaba {error[2]}" for error in errores_sintacticos])
            messagebox.showerror("Errores Sintácticos", mensaje_errores)
        else:
            messagebox.showinfo("Ejecución Exitosa", "El código se ejecutó correctamente y los archivos CSV se generaron si estaban presentes las instrucciones.")

# Función para generar reporte de tokens
def generar_reporte_tokens():
    archivo_reporte = filedialog.asksaveasfilename(defaultextension=".html", filetypes=[("HTML files", "*.html")])
    if archivo_reporte:
        try:
            analizador_lexico.generar_reporte_tokens(archivo_reporte)
            messagebox.showinfo("Reporte Generado", f"Reporte de tokens guardado en {archivo_reporte}")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar el reporte: {e}")

# Función para generar reporte de errores combinados
def generar_reporte_errores():
    archivo_reporte = filedialog.asksaveasfilename(defaultextension=".html", filetypes=[("HTML files", "*.html")])
    if archivo_reporte:
        try:
            with open(archivo_reporte, 'w', encoding='utf-8') as file:
                file.write('<html><body><h1>Reporte de Errores</h1>')

            analizador_lexico.generar_reporte_errores_lexicos(archivo_reporte)

            codigo = codigo_editor.get('1.0', tk.END)
            tokens, errores_lexicos = analizador_lexico.analizar(codigo)
            if not errores_lexicos:
                analizador_sintactico = AnalizadorSintactico(tokens)
                analizador_sintactico.analizar()
                analizador_sintactico.generar_reporte_errores_sintacticos(archivo_reporte)
            
            with open(archivo_reporte, 'a', encoding='utf-8') as file:
                file.write('</body></html>')

            messagebox.showinfo("Reporte Generado", f"Reporte de errores guardado en {archivo_reporte}")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar el reporte: {e}")

# Función para generar el árbol de derivación
def generar_arbol_derivacion():
    archivo_arbol = filedialog.asksaveasfilename(defaultextension=".dot", filetypes=[("DOT files", "*.dot")])
    if archivo_arbol:
        try:
            codigo = codigo_editor.get('1.0', tk.END)
            tokens, errores_lexicos = analizador_lexico.analizar(codigo)
            if not errores_lexicos:
                analizador_sintactico = AnalizadorSintactico(tokens)
                analizador_sintactico.analizar()
                analizador_sintactico.generar_arbol_derivacion(archivo_arbol, archivo_arbol + '.png')
                messagebox.showinfo("Árbol Generado", f"Árbol de derivación guardado en {archivo_arbol}.png y {archivo_arbol}.dot")
            else:
                messagebox.showerror("Errores Léxicos", "Corrige los errores léxicos antes de generar el árbol de derivación.")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar el árbol de derivación: {e}")

# Crear la ventana principal
root = tk.Tk()
root.title("LFP - Proyecto 2")
root.configure(bg='lightblue')

# Centrar la ventana en la pantalla
window_width = 800
window_height = 600
screen_width = root.winfo_screenwidth()
screen_height = root.winfo_screenheight()
position_top = int(screen_height / 2 - window_height / 2)
position_right = int(screen_width / 2 - window_width / 2)
root.geometry(f"{window_width}x{window_height}+{position_right}+{position_top}")

# Crear el menú principal
menu_bar = tk.Menu(root)
root.config(menu=menu_bar)

# Crear el menú 'Archivo'
archivo_menu = tk.Menu(menu_bar, tearoff=0)
menu_bar.add_cascade(label="Archivo", menu=archivo_menu)
archivo_menu.add_command(label="Abrir", command=cargar_archivo)
archivo_menu.add_command(label="Guardar", command=guardar_archivo)
archivo_menu.add_command(label="Guardar Como", command=guardar_como)

# Crear el menú 'Reportes'
reportes_menu = tk.Menu(menu_bar, tearoff=0)
menu_bar.add_cascade(label="Reportes", menu=reportes_menu)
reportes_menu.add_command(label="Tokens", command=generar_reporte_tokens)
reportes_menu.add_command(label="Errores", command=generar_reporte_errores)
reportes_menu.add_command(label="Árbol de Derivación", command=generar_arbol_derivacion)

# Editor de código fuente
codigo_editor = scrolledtext.ScrolledText(root, wrap=tk.WORD, width=90, height=25, font=("Consolas", 12), fg="black", bg="white")
codigo_editor.grid(row=1, column=0, columnspan=3, padx=10, pady=10, sticky="nsew")

# Configurar la grid para expandirse
root.grid_rowconfigure(1, weight=1)
root.grid_columnconfigure(0, weight=1)

# Botón 'Ejecutar'
btn_ejecutar = tk.Button(root, text="Ejecutar", command=ejecutar_codigo, font=("Arial", 12))
btn_ejecutar.grid(row=2, column=0, columnspan=3, pady=10)

# Iniciar el bucle de la interfaz gráfica
root.mainloop()
