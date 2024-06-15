import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk
import graphviz
import os
import shutil
from analizadorLexico import Lexer, TokenType

# Global variable to store the file content
file_content = ""

# Función para cargar el archivo desde el explorador de archivos
def upload_file():
    global file_content
    try:
        filepath = filedialog.askopenfilename(
            title="Seleccionar archivo .code",
            filetypes=(("Archivos de código", "*.code"), ("Todos los archivos", "*.*"))
        )

        if filepath:
            with open(filepath, "r", encoding="utf-8") as file:
                file_content = file.read()
                messagebox.showinfo("Archivo cargado", "Archivo cargado exitosamente.")
    except Exception as e:
        messagebox.showerror("Error", f"No se pudo cargar el archivo: {e}")

# Función para analizar el archivo
def parse_input(content):
    lexer = Lexer(content)
    tokens = lexer.tokenize()

    # Verificar y reportar errores léxicos
    if lexer.errors:
        error_messages = [f"Error léxico: '{char}'" for _, char in lexer.errors]
        messagebox.showerror("Errores léxicos", "\n".join(error_messages))
        return []

    # Imprimir tokens para depuración
    for token in tokens:
        print(token)

    # Realizar análisis sintáctico para validar la estructura
    graphs = []
    current_graph = None
    nodes = []
    connections = []

    def expect(expected_type, expected_value=None):
        nonlocal i
        if i >= len(tokens):
            raise ValueError(f"Esperado {expected_type} pero encontrado fin de archivo")
        token, value = tokens[i]
        if token != expected_type or (expected_value is not None and value != expected_value):
            raise ValueError(f"Esperado {expected_type} '{expected_value}' pero encontrado {token} '{value}'")
        i += 1
        return value

    i = 0
    try:
        while i < len(tokens):
            token, value = tokens[i]
            if token == TokenType.SEPARATOR and value == '...':
                if current_graph:
                    graphs.append((current_graph, nodes, connections))
                current_graph = None
                nodes = []
                connections = []
                i += 1  # Skip '...'
            elif token == TokenType.IDENTIFIER and value == 'nombre':
                if current_graph:
                    graphs.append((current_graph, nodes, connections))
                current_graph = None
                nodes = []
                connections = []
                expect(TokenType.IDENTIFIER, 'nombre')
                expect(TokenType.ARROW)
                current_graph = expect(TokenType.STRING)
                expect(TokenType.SEMICOLON)
            elif token == TokenType.IDENTIFIER and value == 'nodos':
                expect(TokenType.IDENTIFIER, 'nodos')
                expect(TokenType.ARROW)
                expect(TokenType.LIST_START)
                while tokens[i][0] != TokenType.LIST_END:
                    node_id = expect(TokenType.STRING)
                    expect(TokenType.COLON)
                    node_label = expect(TokenType.STRING)
                    nodes.append((node_id.strip(), node_label.strip()))
                    if tokens[i][0] == TokenType.COMMA:
                        expect(TokenType.COMMA)
                expect(TokenType.LIST_END)
                expect(TokenType.SEMICOLON)
            elif token == TokenType.IDENTIFIER and value == 'conexiones':
                expect(TokenType.IDENTIFIER, 'conexiones')
                expect(TokenType.ARROW)
                expect(TokenType.LIST_START)
                while tokens[i][0] != TokenType.LIST_END:
                    expect(TokenType.DICT_START)
                    src = expect(TokenType.STRING)
                    expect(TokenType.GREATER_THAN)
                    dst = expect(TokenType.STRING)
                    connections.append((src.strip(), dst.strip()))
                    expect(TokenType.DICT_END)
                    if tokens[i][0] == TokenType.COMMA:
                        expect(TokenType.COMMA)
                expect(TokenType.LIST_END)
                expect(TokenType.SEMICOLON)
            else:
                i += 1

        if current_graph:
            graphs.append((current_graph, nodes, connections))

    except ValueError as ve:
        messagebox.showerror("Errores sintácticos", str(ve))
        return []

    return graphs

# Función para generar el código DOT
def generate_dot(graph_name, nodes, connections):
    dot = f'digraph "{graph_name}" {{\n'
    for node_id, node_label in nodes:
        dot += f'    {node_id} [label="{node_label}"];\n'
    for src, dst in connections:
        dot += f'    {src} -> {dst};\n'
    dot += f'    label="{graph_name}";\n'
    dot += "}"
    return dot

# Función para crear los grafos y mostrar las imágenes
def run_file():
    global file_content
    if not file_content:
        messagebox.showwarning("Ejecutar archivo", "Primero carga un archivo.")
        return

    clean_temp_files()

    graphs = parse_input(file_content)
    
    if not graphs:
        return

    for idx, (graph_name, nodes, connections) in enumerate(graphs):
        dot_code = generate_dot(graph_name, nodes, connections)
        graph = graphviz.Source(dot_code)
        graph.render(filename=f'grafos/grafo_{idx}', format='png', cleanup=True)
    
    load_images(len(graphs))

def load_images(num_graphs):
    for widget in image_frame.winfo_children():
        widget.destroy()

    for idx in range(num_graphs):
        img_path = f'grafos/grafo_{idx}.png'
        if os.path.exists(img_path):
            photo = ImageTk.PhotoImage(Image.open(img_path).resize((600, 400)))
            img_label = ttk.Label(image_frame, image=photo)
            img_label.image = photo
            img_label.pack(pady=10)

def clean_temp_files():
    temp_dir = "grafos"
    if os.path.exists(temp_dir):
        shutil.rmtree(temp_dir)

def on_closing():
    clean_temp_files()
    root.destroy()

# Función para mostrar reportes de tokens
def show_reporteTokens():
    global file_content
    if not file_content:
        messagebox.showwarning("Reporte de Tokens", "Primero carga un archivo.")
        return

    lexer = Lexer(file_content)
    tokens = lexer.tokenize()
    save_path = filedialog.asksaveasfilename(
        title="Guardar reporte de tokens",
        defaultextension=".html",
        filetypes=(("Archivos HTML", "*.html"), ("Todos los archivos", "*.*"))
    )

    if save_path:
        with open(save_path, 'w', encoding='utf-8') as file:
            file.write('<html><head><title>Reporte de Tokens</title></head><body><table border="1">')
            file.write('<tr><th>Tipo</th><th>Valor</th></tr>')
            for token, value in tokens:
                file.write(f'<tr><td>{token}</td><td>{value}</td></tr>')
            file.write('</table></body></html>')
        messagebox.showinfo("Reporte de Tokens", "Reporte de tokens guardado exitosamente.")

# Función para mostrar reportes de errores
def show_reporteErrores():
    messagebox.showinfo("Reporte de Errores", "Actualmente no se manejan errores explícitos en el lexer.")

# Función que maneja el cambio de opciones en el menú
def on_option_change(*args):
    option = selected_option.get()
    if option == "Reporte de Tokens":
        show_reporteTokens()
    elif option == "Reporte de errores":
        show_reporteErrores()

# Función para centrar la ventana
def center_window(root, width=800, height=800):
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    x = (screen_width - width) // 2
    y = (screen_height - height) // 2
    root.geometry(f"{width}x{height}+{x}+{y}")

# Crear la ventana principal
root = tk.Tk()
root.title("Grafos Guatemala")
center_window(root)

# Crear un Frame para contener los widgets
frame = ttk.Frame(root)
frame.place(relx=0.5, rely=0.5, anchor='center')

# Crear etiquetas de texto
label1 = ttk.Label(root, text="Grafos Guatemala - Proyecto 1")
label1.pack(pady=5)
label1.place(x=10, y=20)

# Crear un StringVar para rastrear la opción seleccionada
selected_option = tk.StringVar()
selected_option.set("Seleccione una opción")

# Crear un OptionMenu para desplegar opciones
options = ["Seleccione una opción", "Reporte de Tokens", "Reporte de errores"]
option_menu = ttk.OptionMenu(root, selected_option, *options)
option_menu.pack(pady=5)
option_menu.place(x=10, y=350)

# Agregar un evento para cuando la opción cambie
selected_option.trace("w", on_option_change)

# Crear botones y ponerlos en ubicación específica de la ventana
button_uploadFile = ttk.Button(root, text="Cargar Archivo", command=upload_file)
button_runFile = ttk.Button(root, text="Ejecutar Archivo", command=run_file) 
button_uploadFile.pack(pady=10)
button_runFile.pack(pady=10)
button_uploadFile.place(x=20, y=400)
button_runFile.place(x=20, y=450)

# Crear un Frame para mostrar las imágenes
image_frame = ttk.Frame(root)
image_frame.pack(pady=10)
image_frame.place(x=175, y=95)

# Iniciar el bucle principal de Tkinter
root.mainloop()

# Limpiar archivos temporales al cerrar
root.protocol("WM_DELETE_WINDOW", on_closing)
