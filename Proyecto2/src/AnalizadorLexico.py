import os
from Token import Token
from Error import Error

class AnalizadorLexico:
    def __init__(self):
        self.tokens = []
        self.errores = []
        self.linea = 1
        self.columna = 1
        self.token_actual = ""

    def agregar_token(self, lexema, tipo):
        self.tokens.append(Token(lexema, tipo, self.linea, self.columna))
        self.columna += len(lexema)
        self.token_actual = lexema

    def agregar_error(self, caracter):
        self.errores.append(Error('Léxico', f'Carácter no reconocido: {caracter}', self.linea, self.columna))
        self.columna += 1

    def es_espacio(self, caracter):
        return caracter in ' \t'

    def es_nueva_linea(self, caracter):
        return caracter == '\n'

    def es_digito(self, caracter):
        return caracter.isdigit()

    def es_letra(self, caracter):
        return caracter.isalpha() or caracter == '_'

    def analizar(self, codigo):
        i = 0
        while i < len(codigo):
            caracter = codigo[i]
            self.token_actual = ""

            if self.es_espacio(caracter):
                self.columna += 1
                i += 1
            elif self.es_nueva_linea(caracter):
                self.linea += 1
                self.columna = 1
                i += 1
            elif caracter == '/' and i + 1 < len(codigo) and codigo[i + 1] == '/':
                while i < len(codigo) and not self.es_nueva_linea(codigo[i]):
                    i += 1
            elif caracter == '/' and i + 1 < len(codigo) and codigo[i + 1] == '*':
                i += 2
                while i < len(codigo) - 1 and not (codigo[i] == '*' and codigo[i + 1] == '/'):
                    if self.es_nueva_linea(codigo[i]):
                        self.linea += 1
                        self.columna = 1
                    else:
                        self.columna += 1
                    i += 1
                i += 2
            elif caracter == '[':
                self.agregar_token(caracter, 'LBRACKET')
                i += 1
            elif caracter == ']':
                self.agregar_token(caracter, 'RBRACKET')
                i += 1
            elif caracter == ';':
                self.agregar_token(caracter, 'SEMICOLON')
                i += 1
            elif caracter == ',':
                self.agregar_token(caracter, 'COMMA')
                i += 1
            elif caracter == '=':
                self.agregar_token(caracter, 'EQUALS')
                i += 1
            elif caracter == '(':
                self.agregar_token(caracter, 'LPAREN')
                i += 1
            elif caracter == ')':
                self.agregar_token(caracter, 'RPAREN')
                i += 1
            elif caracter == '.':
                self.agregar_token(caracter, 'DOT')
                i += 1
            elif self.es_digito(caracter):
                num = caracter
                i += 1
                while i < len(codigo) and self.es_digito(codigo[i]):
                    num += codigo[i]
                    i += 1
                self.agregar_token(num, 'NUMBER')
            elif self.es_letra(caracter):
                ident = caracter
                i += 1
                while i < len(codigo) and (self.es_letra(codigo[i]) or self.es_digito(codigo[i])):
                    ident += codigo[i]
                    i += 1
                if ident == 'Array':
                    self.agregar_token(ident, 'ARRAY')
                elif ident == 'new':
                    self.agregar_token(ident, 'NEW')
                elif ident == 'sort':
                    self.agregar_token(ident, 'SORT')
                elif ident == 'save':
                    self.agregar_token(ident, 'SAVE')
                elif ident == 'asc':
                    self.agregar_token(ident, 'ASC')
                elif ident == 'FALSE':
                    self.agregar_token(ident, 'FALSE')
                else:
                    self.agregar_token(ident, 'IDENTIFIER')
            elif caracter == '"':
                cadena = caracter
                i += 1
                while i < len(codigo) and codigo[i] != '"':
                    cadena += codigo[i]
                    i += 1
                cadena += '"'
                i += 1
                self.agregar_token(cadena, 'STRING')
            else:
                self.agregar_error(caracter)
                i += 1

        return self.tokens, self.errores

    def analizar_archivo(self, archivo):
        try:
            archivo = os.path.abspath(archivo)
            with open(archivo, 'r', encoding='utf-8') as file:
                codigo = file.read()
                tokens, errores = self.analizar(codigo)

                print("Tokens:")
                for token in tokens:
                    print(token)

                if errores:
                    print("\nErrores Léxicos:")
                    for error in errores:
                        print(error)
                else:
                    print("\nNo se encontraron errores léxicos.")
        except Exception as e:
            print(f"Error al abrir el archivo: {e}")

    def generar_reporte_errores_lexicos(self, archivo_reporte):
        try:
            with open(archivo_reporte, 'a', encoding='utf-8') as file:
                file.write('<h2>Errores Léxicos</h2>')
                file.write('<table border="1"><tr><th>Token</th><th>Lexema</th><th>Fila</th><th>Columna</th><th>Caracter de Error</th></tr>')
                for error in self.errores:
                    file.write(f'<tr><td>{self.token_actual}</td><td>{self.token_actual}</td><td>{error.linea}</td><td>{error.columna}</td><td>{error.descripcion}</td></tr>')
                file.write('</table>')
            print(f"Reporte de errores léxicos agregado a {archivo_reporte}")
        except Exception as e:
            print(f"Error al generar el reporte de errores léxicos: {e}")

# Prueba del analizador léxico con generación de reportes
if __name__ == "__main__":
    archivo = 'Proyecto2/Archivos de prueba/basic-input.lfp'  # Cambia esto a la ruta de tu archivo de entrada
    analizador = AnalizadorLexico()
    analizador.analizar_archivo(archivo)
    archivo_reporte_errores = 'reporte_errores.html'  # Ruta para guardar el reporte de errores
    analizador.generar_reporte_errores_lexicos(archivo_reporte_errores)
    