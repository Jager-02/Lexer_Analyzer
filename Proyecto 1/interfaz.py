import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk
import graphviz
import os
import shutil
from analizadorLexico import Lexer, TokenType

file_content = ""
images = []
current_image_index = 0
errors = []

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

def parse_input(content):
    lexer = Lexer(content)
    tokens = lexer.tokenize()
    global errors
    errors = lexer.errors

    if lexer.errors:
        error_messages = [f"Error léxico en posición {pos}: '{char}'" for pos, char in lexer.errors]
        messagebox.showerror("Errores léxicos", "\n".join(error_messages))

    for token in tokens:
        print(token)

    graphs = []
    current_graph = None
    nodes = []
    connections = []

    def expect(expected_type, expected_value=None):
        nonlocal i
        if i >= len(tokens):
            errors.append((i, f"Esperado {expected_type} pero encontrado fin de archivo"))
            return None
        token, value = tokens[i]
        if token != expected_type or (expected_value is not None and value != expected_value):
            errors.append((i, f"Esperado {expected_type.name} '{expected_value}' pero encontrado {token.name} '{value}'"))
            return None
        i += 1
        return value

    i = 0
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
                if node_id and node_label:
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
                if src and dst:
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

    return graphs

def generate_dot(graph_name, nodes, connections):
    dot = f'digraph "{graph_name}" {{\n'
    for node_id, node_label in nodes:
        dot += f'    {node_id} [label="{node_label}"];\n'
    for src, dst in connections:
        dot += f'    {src} -> {dst};\n'
    dot += f'    label="{graph_name}";\n'
    dot += "}"
    return dot

def run_file():
    global file_content, images, current_image_index
    if not file_content:
        messagebox.showwarning("Ejecutar archivo", "Primero carga un archivo.")
        return

    clean_temp_files()
    os.makedirs("grafos", exist_ok=True)

    graphs = parse_input(file_content)
    
    if errors:
        messagebox.showwarning("Errores encontrados", "El código tiene errores, genere el reporte de errores para más información.")
        return

    if not graphs:
        return

    images = []
    current_image_index = 0

    for idx, (graph_name, nodes, connections) in enumerate(graphs):
        dot_code = generate_dot(graph_name, nodes, connections)
        graph = graphviz.Source(dot_code)
        image_path = os.path.join("grafos", f"grafo_{idx}")
        graph.render(filename=image_path, format='png', cleanup=True)
        image_path_with_extension = f"{image_path}.png"
        print(f"Generated image path: {image_path_with_extension}")
        if os.path.exists(image_path_with_extension):
            images.append(image_path_with_extension)
        else:
            print(f"Error: La imagen {image_path_with_extension} no se creó correctamente")

    if images:
        display_image(0)
    else:
        messagebox.showerror("Error", "No se pudieron generar las imágenes de los grafos.")

def display_image(index):
    global current_image_index
    if 0 <= index < len(images):
        current_image_index = index
        img_path = images[index]
        if os.path.exists(img_path):
            print(f"Displaying image: {img_path}")
            img = Image.open(img_path)
            photo = ImageTk.PhotoImage(img)
            img_label.configure(image=photo)
            img_label.image = photo
            img_canvas.config(scrollregion=img_canvas.bbox(tk.ALL))
            update_navigation_buttons()
        else:
            print(f"Error: La imagen {img_path} no existe en la ruta especificada")

def update_navigation_buttons():
    prev_button.config(state=tk.NORMAL if current_image_index > 0 else tk.DISABLED)
    next_button.config(state=tk.NORMAL if current_image_index < len(images) - 1 else tk.DISABLED)

def show_previous_image():
    display_image(current_image_index - 1)

def show_next_image():
    display_image(current_image_index + 1)

def clean_temp_files():
    temp_dir = "grafos"
    if os.path.exists(temp_dir):
        shutil.rmtree(temp_dir)

def on_closing():
    clean_temp_files()
    root.destroy()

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

def show_reporteErrores():
    global errors
    if not errors:
        messagebox.showinfo("Reporte de Errores", "No hay errores para reportar.")
        return

    save_path = filedialog.asksaveasfilename(
        title="Guardar reporte de errores",
        defaultextension=".html",
        filetypes=(("Archivos HTML", "*.html"), ("Todos los archivos", "*.*"))
    )

    if save_path:
        with open(save_path, 'w', encoding='utf-8') as file:
            file.write('<html><head><title>Reporte de Errores</title></head><body><table border="1">')
            file.write('<tr><th>Posición</th><th>Error</th></tr>')
            for pos, error in errors:
                file.write(f'<tr><td>{pos}</td><td>{error}</td></tr>')
            file.write('</table></body></html>')
        messagebox.showinfo("Reporte de Errores", "Reporte de errores guardado exitosamente.")

def on_option_change(*args):
    option = selected_option.get()
    if option == "Reporte de Tokens":
        show_reporteTokens()
    elif option == "Reporte de errores":
        show_reporteErrores()

def center_window(root, width=1200, height=800):
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    x = (screen_width - width) // 2
    y = (screen_height - height) // 2
    root.geometry(f"{width}x{height}+{x}+{y}")

def on_mousewheel(event):
    img_canvas.yview_scroll(int(-1*(event.delta/120)), "units")

def on_shift_mousewheel(event):
    img_canvas.xview_scroll(int(-1*(event.delta/120)), "units")

# Crear la ventana principal
root = tk.Tk()
root.title("Grafos Guatemala")
center_window(root)

# Crear un estilo para la aplicación
style = ttk.Style()
style.theme_use("clam")

# Crear un menú
menu_bar = tk.Menu(root)
file_menu = tk.Menu(menu_bar, tearoff=0)
file_menu.add_command(label="Cargar Archivo", command=upload_file)
file_menu.add_command(label="Ejecutar Archivo", command=run_file)
file_menu.add_separator()
file_menu.add_command(label="Salir", command=on_closing)
menu_bar.add_cascade(label="Archivo", menu=file_menu)

report_menu = tk.Menu(menu_bar, tearoff=0)
report_menu.add_command(label="Reporte de Tokens", command=show_reporteTokens)
report_menu.add_command(label="Reporte de Errores", command=show_reporteErrores)
menu_bar.add_cascade(label="Reportes", menu=report_menu)

root.config(menu=menu_bar)

#Frame principal
main_frame = ttk.Frame(root, padding="10 10 10 10")
main_frame.grid(column=0, row=0, sticky=(tk.W, tk.E, tk.N, tk.S))
root.columnconfigure(0, weight=1)
root.rowconfigure(0, weight=1)

#LabelFrame para las opciones
options_frame = ttk.LabelFrame(main_frame, text="Opciones")
options_frame.grid(column=0, row=0, sticky=(tk.W, tk.E))

button_uploadFile = ttk.Button(options_frame, text="Cargar Archivo", command=upload_file)
button_runFile = ttk.Button(options_frame, text="Ejecutar Archivo", command=run_file) 
button_uploadFile.grid(column=0, row=0, padx=5, pady=5)
button_runFile.grid(column=1, row=0, padx=5, pady=5)

#Frame para mostrar las imágenes
image_frame = ttk.LabelFrame(main_frame, text="Grafos Generados")
image_frame.grid(column=0, row=1, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)
image_frame.columnconfigure(0, weight=1)
image_frame.rowconfigure(0, weight=1)

#Canvas y un frame para la imagen
img_canvas = tk.Canvas(image_frame, width=800, height=600)
img_canvas.grid(row=0, column=0, sticky="news")

#Añadir scrollbars al canvas
scroll_y = tk.Scrollbar(image_frame, orient="vertical", command=img_canvas.yview)
scroll_y.grid(row=0, column=1, sticky="ns")
scroll_x = tk.Scrollbar(image_frame, orient="horizontal", command=img_canvas.xview)
scroll_x.grid(row=1, column=0, sticky="ew")

img_canvas.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)

# Crear el label para la imagen dentro del canvas
img_label = ttk.Label(img_canvas)
img_label_window = img_canvas.create_window((0,0), window=img_label, anchor="nw")

# Asociar el evento de desplazamiento del ratón con el canvas
img_canvas.bind_all("<MouseWheel>", on_mousewheel)
img_canvas.bind_all("<Shift-MouseWheel>", on_shift_mousewheel)

# Crear botones de navegación
nav_frame = ttk.Frame(main_frame)
nav_frame.grid(column=0, row=2, pady=5)

prev_button = ttk.Button(nav_frame, text="<-", command=show_previous_image)
prev_button.grid(column=0, row=0, padx=5)

next_button = ttk.Button(nav_frame, text="->", command=show_next_image)
next_button.grid(column=1, row=0, padx=5)

# Crear un StringVar para rastrear la opción seleccionada
selected_option = tk.StringVar()
selected_option.set("Seleccione una opción")

# Crear un OptionMenu para desplegar opciones
options = ["Seleccione una opción", "Reporte de Tokens", "Reporte de errores"]
option_menu = ttk.OptionMenu(options_frame, selected_option, *options)
option_menu.grid(column=2, row=0, padx=5, pady=5)

# Agregar un evento para cuando la opción cambie
selected_option.trace("w", on_option_change)

# Iniciar el bucle principal de Tkinter
root.mainloop()

# Limpiar archivos temporales al cerrar
root.protocol("WM_DELETE_WINDOW", on_closing)
