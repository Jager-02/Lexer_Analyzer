import tkinter as tk
from tkinter import filedialog, messagebox
import graphviz
from analizadorLexico import Lexer, TokenType
from error import Error
from my_token import Token
from parser1 import Parser, Node

def abrir_archivo():
    file_path = filedialog.askopenfilename(filetypes=[("Archivos LFP", "*.lfp")])
    if file_path:
        with open(file_path, "r") as file:
            text_area.delete(1.0, tk.END)
            text_area.insert(tk.END, file.read())

def guardar_archivo():
    file_path = filedialog.asksaveasfilename(defaultextension=".lfp", filetypes=[("Archivos LFP", "*.lfp")])
    if file_path:
        with open(file_path, "w") as file:
            file.write(text_area.get(1.0, tk.END))

def ejecutar_codigo():
    codigo = text_area.get(1.0, tk.END)
    lexer = Lexer(codigo)
    tokens = lexer.tokenize()
    if lexer.errors:
        messagebox.showerror("Errores léxicos", "\n".join([f"Línea {line}, Columna {col}: '{char}'" for line, col, char in lexer.errors]))
        return

    parser = Parser(tokens)
    parser.parse()
    if parser.errors:
        messagebox.showerror("Errores sintácticos", "\n".join([f"Línea {line}, Columna {col}: {msg}" for line, col, msg in parser.errors]))
        return

    messagebox.showinfo("Éxito", "El código se ejecutó correctamente.")

def generar_reporte_tokens():
    codigo = text_area.get(1.0, tk.END)
    lexer = Lexer(codigo)
    tokens = lexer.tokenize()
    save_path = filedialog.asksaveasfilename(defaultextension=".html", filetypes=[("Archivos HTML", "*.html")])
    if save_path:
        with open(save_path, "w", encoding="utf-8") as file:
            file.write("<html><head><title>Reporte de Tokens</title></head><body>")
            file.write("<h1>Reporte de Tokens</h1>")
            file.write("<table border='1'><tr><th>Tipo</th><th>Lexema</th><th>Línea</th><th>Columna</th></tr>")
            for token in tokens:
                file.write(f"<tr><td>{token.type}</td><td>{token.value}</td><td>{token.line}</td><td>{token.column}</td></tr>")
            file.write("</table></body></html>")
        messagebox.showinfo("Reporte de Tokens", "Reporte de tokens generado exitosamente.")

def generar_reporte_errores():
    codigo = text_area.get(1.0, tk.END)
    lexer = Lexer(codigo)
    lexer.tokenize()
    save_path = filedialog.asksaveasfilename(defaultextension=".html", filetypes=[("Archivos HTML", "*.html")])
    if save_path:
        with open(save_path, "w", encoding="utf-8") as file:
            file.write("<html><head><title>Reporte de Errores</title></head><body>")
            file.write("<h1>Reporte de Errores Léxicos</h1>")
            file.write("<table border='1'><tr><th>Línea</th><th>Columna</th><th>Error</th></tr>")
            for line, col, char in lexer.errors:
                file.write(f"<tr><td>{line}</td><td>{col}</td><td>Carácter inesperado: '{char}'</td></tr>")
            file.write("</table></body></html>")
        messagebox.showinfo("Reporte de Errores", "Reporte de errores léxicos generado exitosamente.")

def generar_reporte_arbol():
    codigo = text_area.get(1.0, tk.END)
    lexer = Lexer(codigo)
    tokens = lexer.tokenize()
    parser = Parser(tokens)
    root = parser.parse()
    if parser.errors:
        messagebox.showerror("Errores sintácticos", "\n".join([f"Línea {line}, Columna {col}: {msg}" for line, col, msg in parser.errors]))
        return

    save_path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("Imagen PNG", "*.png")])
    if save_path:
        dot = graphviz.Digraph()
        def add_nodes_edges(node, parent=None):
            dot.node(node.name)
            if parent:
                dot.edge(parent.name, node.name)
            for child in node.children:
                add_nodes_edges(child, node)
        
        add_nodes_edges(root)
        dot.render(save_path, format='png', cleanup=True)
        messagebox.showinfo("Reporte de Árbol de Derivación", "Reporte de árbol de derivación generado exitosamente.")

def prueba_analizador():
    codigo = """// Declaro mi nuevo array
Array array_basico = new Array [50, 48, 78, 69, 550, 7, 80];

//Lo ordeno de forma descendente
array_basico.sort( asc = FALSE );

/* Guardo el array en un csv para usarlo después */
array_basico.save("array1_ordenado_descendente.csv");"""
    lexer = Lexer(codigo)
    tokens = lexer.tokenize()
    print("Tokens:")
    for token in tokens:
        print(token)
    if lexer.errors:
        print("Errores léxicos:")
        for error in lexer.errors:
            print(error)

    parser = Parser(tokens)
    root = parser.parse()
    print("\nErrores sintácticos:")
    for error in parser.errors:
        print(error)

    print("\nÁrbol de derivación:")
    def print_tree(node, indent=""):
        print(indent + node.name)
        for child in node.children:
            print_tree(child, indent + "  ")
    print_tree(root)

# Crear la ventana principal
root = tk.Tk()
root.title("LFP - Proyecto 2")

# Configuración de la ventana
root.geometry("800x600")
root.configure(bg="#87CEEB")

# Crear el menú
menu_bar = tk.Menu(root)
archivo_menu = tk.Menu(menu_bar, tearoff=0)
archivo_menu.add_command(label="Abrir", command=abrir_archivo)
archivo_menu.add_command(label="Guardar", command=guardar_archivo)
archivo_menu.add_command(label="Guardar Como", command=guardar_archivo)
menu_bar.add_cascade(label="Archivo", menu=archivo_menu)

reportes_menu = tk.Menu(menu_bar, tearoff=0)
reportes_menu.add_command(label="Tokens", command=generar_reporte_tokens)
reportes_menu.add_command(label="Errores", command=generar_reporte_errores)
reportes_menu.add_command(label="Árbol de derivación", command=generar_reporte_arbol)
menu_bar.add_cascade(label="Reportes", menu=reportes_menu)

root.config(menu=menu_bar)

# Crear el área de texto
text_area = tk.Text(root, wrap='word', font=("Consolas", 12), bg="#D3D3D3", fg="#000000")
text_area.pack(expand='yes', fill='both', padx=10, pady=10)

# Botón de ejecutar
execute_button = tk.Button(root, text="Ejecutar", command=ejecutar_codigo, bg="#000000", fg="#FFFFFF", font=("Arial", 12, "bold"))
execute_button.pack(side=tk.BOTTOM, pady=10)

# Botón de prueba
test_button = tk.Button(root, text="Probar Analizador", command=prueba_analizador, bg="#000000", fg="#FFFFFF", font=("Arial", 12, "bold"))
test_button.pack(side=tk.BOTTOM, pady=10)

# Ejecutar el bucle principal de tkinter
root.mainloop()
