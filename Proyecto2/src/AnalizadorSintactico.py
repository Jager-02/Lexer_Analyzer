from Token import Token
from Error import Error
from AnalizadorLexico import AnalizadorLexico
from graphviz import Digraph
import csv

class Nodo:
    def __init__(self, nombre):
        self.nombre = nombre
        self.hijos = []

    def agregar_hijo(self, hijo):
        self.hijos.append(hijo)

    def to_dot(self, dot=None):
        if dot is None:
            dot = Digraph()
            dot.node(self.nombre, self.nombre)
        for hijo in self.hijos:
            dot.node(hijo.nombre, hijo.nombre)
            dot.edge(self.nombre, hijo.nombre)
            hijo.to_dot(dot)
        return dot

class AnalizadorSintactico:
    def __init__(self, tokens):
        self.tokens = tokens
        self.errores = []
        self.indice = 0
        self.token_actual = None
        self.arbol = None
        self.arreglos = {}  # Para almacenar los arreglos

    def obtener_token_actual(self):
        if self.indice < len(self.tokens):
            return self.tokens[self.indice]
        return None

    def avanzar(self):
        self.indice += 1

    def error(self, mensaje, token_esperado):
        token_actual = self.obtener_token_actual()
        if token_actual:
            self.errores.append((token_actual, mensaje, token_esperado))

    def analizar(self):
        self.arbol = self.programa()

    def programa(self):
        nodo = Nodo("Programa")
        while self.obtener_token_actual():
            nodo.agregar_hijo(self.instruccion())
        return nodo

    def instruccion(self):
        token_actual = self.obtener_token_actual()
        if token_actual and token_actual.tipo == 'ARRAY':
            return self.declaracion_arreglo()
        elif token_actual and token_actual.tipo == 'IDENTIFIER':
            return self.llamada_metodo()
        else:
            self.error('Se esperaba una declaración de arreglo o una llamada a método', 'ARRAY or IDENTIFIER')
            self.avanzar()
            return Nodo("Error")

    def declaracion_arreglo(self):
        nodo = Nodo("DeclaracionArreglo")
        token_actual = self.obtener_token_actual()
        if token_actual and token_actual.tipo == 'ARRAY':
            nodo.agregar_hijo(Nodo(token_actual.lexema))
            self.avanzar()
            token_actual = self.obtener_token_actual()
            if token_actual and token_actual.tipo == 'IDENTIFIER':
                nombre_arreglo = token_actual.lexema
                nodo.agregar_hijo(Nodo(token_actual.lexema))
                self.avanzar()
                token_actual = self.obtener_token_actual()
                if token_actual and token_actual.tipo == 'EQUALS':
                    nodo.agregar_hijo(Nodo(token_actual.lexema))
                    self.avanzar()
                    token_actual = self.obtener_token_actual()
                    if token_actual and token_actual.tipo == 'NEW':
                        nodo.agregar_hijo(Nodo(token_actual.lexema))
                        self.avanzar()
                        token_actual = self.obtener_token_actual()
                        if token_actual and token_actual.tipo == 'ARRAY':
                            nodo.agregar_hijo(Nodo(token_actual.lexema))
                            self.avanzar()
                            token_actual = self.obtener_token_actual()
                            if token_actual and token_actual.tipo == 'LBRACKET':
                                nodo.agregar_hijo(Nodo(token_actual.lexema))
                                self.avanzar()
                                lista_numeros = self.lista_numeros()
                                nodo.agregar_hijo(lista_numeros[0])
                                self.arreglos[nombre_arreglo] = lista_numeros[1]
                                token_actual = self.obtener_token_actual()
                                if token_actual and token_actual.tipo == 'RBRACKET':
                                    nodo.agregar_hijo(Nodo(token_actual.lexema))
                                    self.avanzar()
                                    token_actual = self.obtener_token_actual()
                                    if token_actual and token_actual.tipo == 'SEMICOLON':
                                        nodo.agregar_hijo(Nodo(token_actual.lexema))
                                        self.avanzar()
                                        return nodo
                                    else:
                                        self.error('Se esperaba ";"', 'SEMICOLON')
                                else:
                                    self.error('Se esperaba "]"', 'RBRACKET')
                            else:
                                self.error('Se esperaba "["', 'LBRACKET')
                        else:
                            self.error('Se esperaba "Array" después de "new"', 'ARRAY')
                    else:
                        self.error('Se esperaba "new"', 'NEW')
                else:
                    self.error('Se esperaba "="', 'EQUALS')
            else:
                self.error('Se esperaba un identificador', 'IDENTIFIER')
        else:
            self.error('Se esperaba "Array"', 'ARRAY')
        return nodo

    def llamada_metodo(self):
        nodo = Nodo("LlamadaMetodo")
        token_actual = self.obtener_token_actual()
        if token_actual and token_actual.tipo == 'IDENTIFIER':
            nombre_arreglo = token_actual.lexema
            nodo.agregar_hijo(Nodo(token_actual.lexema))
            self.avanzar()
            token_actual = self.obtener_token_actual()
            if token_actual and token_actual.tipo == 'DOT':
                nodo.agregar_hijo(Nodo(token_actual.lexema))
                self.avanzar()
                token_actual = self.obtener_token_actual()
                if token_actual and (token_actual.lexema.lower() == 'sort' or token_actual.lexema.lower() == 'save'):
                    metodo_tipo = token_actual.lexema.lower()
                    nodo.agregar_hijo(Nodo(token_actual.lexema))
                    self.avanzar()
                    token_actual = self.obtener_token_actual()
                    if token_actual and token_actual.tipo == 'LPAREN':
                        nodo.agregar_hijo(Nodo(token_actual.lexema))
                        self.avanzar()
                        if metodo_tipo == 'sort':
                            nodo.agregar_hijo(self.argumentos_sort(nombre_arreglo))
                        elif metodo_tipo == 'save':
                            nodo.agregar_hijo(self.argumentos_save(nombre_arreglo))
                        token_actual = self.obtener_token_actual()
                        if token_actual and token_actual.tipo == 'RPAREN':
                            nodo.agregar_hijo(Nodo(token_actual.lexema))
                            self.avanzar()
                            token_actual = self.obtener_token_actual()
                            if token_actual and token_actual.tipo == 'SEMICOLON':
                                nodo.agregar_hijo(Nodo(token_actual.lexema))
                                self.avanzar()
                                return nodo
                            else:
                                self.error('Se esperaba ";"', 'SEMICOLON')
                        else:
                            self.error('Se esperaba ")"', 'RPAREN')
                    else:
                        self.error('Se esperaba "("', 'LPAREN')
                else:
                    self.error('Se esperaba un método "sort" o "save"', 'SORT or SAVE')
            else:
                self.error('Se esperaba "."', 'DOT')
        else:
            self.error('Se esperaba un identificador', 'IDENTIFIER')
        return nodo

    def argumentos_sort(self, nombre_arreglo):
        nodo = Nodo("ArgumentosSort")
        token_actual = self.obtener_token_actual()
        if token_actual and token_actual.tipo == 'ASC':
            nodo.agregar_hijo(Nodo(token_actual.lexema))
            self.avanzar()
            token_actual = self.obtener_token_actual()
            if token_actual and token_actual.tipo == 'EQUALS':
                nodo.agregar_hijo(Nodo(token_actual.lexema))
                self.avanzar()
                token_actual = self.obtener_token_actual()
                if token_actual and (token_actual.lexema == 'TRUE' or token_actual.lexema == 'FALSE'):
                    orden_ascendente = token_actual.lexema == 'TRUE'
                    nodo.agregar_hijo(Nodo(token_actual.lexema))
                    self.avanzar()
                    self.ordenar_arreglo(nombre_arreglo, orden_ascendente)
                else:
                    self.error('Se esperaba "TRUE" o "FALSE"', 'TRUE or FALSE')
            else:
                self.error('Se esperaba "="', 'EQUALS')
        else:
            self.error('Se esperaba "asc"', 'ASC')
        return nodo

    def argumentos_save(self, nombre_arreglo):
        nodo = Nodo("ArgumentosSave")
        token_actual = self.obtener_token_actual()
        if token_actual and token_actual.tipo == 'STRING':
            ruta_archivo = token_actual.lexema.strip('"')
            nodo.agregar_hijo(Nodo(token_actual.lexema))
            self.avanzar()
            self.guardar_csv(nombre_arreglo, ruta_archivo)
        else:
            self.error('Se esperaba una cadena', 'STRING')
        return nodo

    def lista_numeros(self):
        nodo = Nodo("ListaNumeros")
        numeros = []
        numero_nodo, numero_valor = self.numero()
        nodo.agregar_hijo(numero_nodo)
        numeros.append(numero_valor)
        token_actual = self.obtener_token_actual()
        while token_actual and token_actual.tipo == 'COMMA':
            nodo.agregar_hijo(Nodo(token_actual.lexema))
            self.avanzar()
            numero_nodo, numero_valor = self.numero()
            nodo.agregar_hijo(numero_nodo)
            numeros.append(numero_valor)
            token_actual = self.obtener_token_actual()
        return nodo, numeros

    def numero(self):
        nodo = Nodo("Numero")
        token_actual = self.obtener_token_actual()
        if token_actual and token_actual.tipo == 'NUMBER':
            nodo.agregar_hijo(Nodo(token_actual.lexema))
            self.avanzar()
            return nodo, int(token_actual.lexema)
        else:
            self.error('Se esperaba un número', 'NUMBER')
        return nodo, None

    def generar_arbol_derivacion(self, archivo_arbol, archivo_imagen):
        try:
            dot = self.arbol.to_dot()
            dot.render(archivo_arbol, format='png')
            dot.save(archivo_arbol + '.dot')
            print(f"Árbol de derivación generado en {archivo_arbol}.png y {archivo_arbol}.dot")
        except Exception as e:
            print(f"Error al generar el árbol de derivación: {e}")

    def ordenar_arreglo(self, nombre_arreglo, ascendente):
        try:
            arreglo = self.arreglos.get(nombre_arreglo, [])
            for i in range(len(arreglo)):
                for j in range(i + 1, len(arreglo)):
                    if (ascendente and arreglo[i] > arreglo[j]) or (not ascendente and arreglo[i] < arreglo[j]):
                        arreglo[i], arreglo[j] = arreglo[j], arreglo[i]
            self.arreglos[nombre_arreglo] = arreglo
            print(f"Arreglo {nombre_arreglo} ordenado {'ascendente' if ascendente else 'descendente'}: {arreglo}")
        except Exception as e:
            print(f"Error al ordenar el arreglo {nombre_arreglo}: {e}")

    def guardar_csv(self, nombre_arreglo, ruta_archivo):
        try:
            datos = self.arreglos.get(nombre_arreglo, [])
            with open(ruta_archivo, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow(['data'])
                for dato in datos:
                    writer.writerow([dato])
            print(f"Archivo CSV guardado en {ruta_archivo}")
        except Exception as e:
            print(f"Error al guardar el archivo CSV: {e}")

    def generar_reporte_errores_sintacticos(self, archivo_reporte):
        try:
            with open(archivo_reporte, 'a', encoding='utf-8') as file:
                file.write('<h2>Errores Sintácticos</h2>\n')
                if self.errores:
                    for error in self.errores:
                        token, mensaje, esperado = error
                        file.write(f'<p>Error en línea {token.linea}, columna {token.columna}: {mensaje}. Se esperaba {esperado}.</p>\n')
                else:
                    file.write('<p>No se encontraron errores sintácticos.</p>\n')
            print(f"Reporte de errores sintácticos agregado a {archivo_reporte}")
        except Exception as e:
            print(f"Error al generar el reporte de errores sintácticos: {e}")

# Prueba del analizador sintáctico
if __name__ == "__main__":
    archivo = 'prueba2.lfp'  # Cambia esto a la ruta de tu archivo de entrada
    analizador_lexico = AnalizadorLexico()
    analizador_lexico.analizar_archivo(archivo)
    tokens, errores_lexicos = analizador_lexico.tokens, analizador_lexico.errores

    archivo_reporte_errores = 'reporte_errores.html'  # Ruta para guardar el reporte de errores
    analizador_lexico.generar_reporte_errores_lexicos(archivo_reporte_errores)

    if not errores_lexicos:
        analizador = AnalizadorSintactico(tokens)
        analizador.analizar()
        analizador.generar_arbol_derivacion('arbol_derivacion', 'arbol_derivacion.png')
        analizador.generar_reporte_errores_sintacticos(archivo_reporte_errores)
