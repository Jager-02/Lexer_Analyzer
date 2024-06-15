class TokenType:
    IDENTIFIER = 'IDENTIFICADOR'
    STRING = 'CADENA'
    ARROW = 'FLECHA'
    LIST_START = 'INICIO_LISTA'
    LIST_END = 'FIN_LISTA'
    DICT_START = 'INICIO_DICCIONARIO'
    DICT_END = 'FIN_DICCIONARIO'
    SEMICOLON = 'PUNTO_COMA'
    COLON = 'DOS_PUNTOS'
    COMMA = 'COMA'
    SPACE = 'ESPACIO'
    GREATER_THAN = 'MAYOR_QUE'
    EOF = 'FIN_DE_ARCHIVO'
    UNKNOWN = 'DESCONOCIDO'
    ERROR = 'ERROR'
    SEPARATOR = 'SEPARADOR'  # Nuevo tipo de token para '...'

class Lexer:
    def __init__(self, code):
        self.code = code
        self.position = 0
        self.current_char = self.code[self.position]
        self.errors = []

    def advance(self):
        self.position += 1
        if self.position >= len(self.code):
            self.current_char = None  # EOF
        else:
            self.current_char = self.code[self.position]
    
    def tokenize(self):
        tokens = []
        while self.current_char is not None:
            if self.current_char.isspace():
                self.advance()
                continue
            
            if self.current_char.isalpha() or self.current_char == '_':
                tokens.append(self._identifier())
            elif self.current_char == "'":
                tokens.append(self._string())
            elif self.current_char == '[':
                tokens.append((TokenType.LIST_START, '['))
                self.advance()
            elif self.current_char == ']':
                tokens.append((TokenType.LIST_END, ']'))
                self.advance()
            elif self.current_char == '{':
                tokens.append((TokenType.DICT_START, '{'))
                self.advance()
            elif self.current_char == '}':
                tokens.append((TokenType.DICT_END, '}'))
                self.advance()
            elif self.current_char == ';':
                tokens.append((TokenType.SEMICOLON, ';'))
                self.advance()
            elif self.current_char == ':':
                tokens.append((TokenType.COLON, ':'))
                self.advance()
            elif self.current_char == ',':
                tokens.append((TokenType.COMMA, ','))
                self.advance()
            elif self.current_char == '>':
                tokens.append((TokenType.GREATER_THAN, '>'))
                self.advance()
            elif self.current_char == '-' and self.peek() == '>':
                self.advance()
                self.advance()
                tokens.append((TokenType.ARROW, '->'))
            elif self.current_char == '.' and self.peek() == '.' and self.peek(2) == '.':
                self.advance()
                self.advance()
                self.advance()
                tokens.append((TokenType.SEPARATOR, '...'))
            else:
                self.errors.append((TokenType.ERROR, self.current_char))
                self.advance()
        
        tokens.append((TokenType.EOF, 'EOF'))
        return tokens
    
    def _identifier(self):
        result = ''
        while self.current_char is not None and (self.current_char.isalnum() or self.current_char == '_'):
            result += self.current_char
            self.advance()
        return (TokenType.IDENTIFIER, result)
    
    def _string(self):
        result = ''
        self.advance()  # Skip the opening quote
        while self.current_char is not None and self.current_char != "'":
            result += self.current_char
            self.advance()
        if self.current_char == "'":
            self.advance()  # Skip the closing quote
            return (TokenType.STRING, result)
        else:
            self.errors.append((TokenType.ERROR, result))
            return (TokenType.STRING, result)  # Handle unterminated string as error
    
    def peek(self, steps=1):
        peek_pos = self.position + steps
        if peek_pos >= len(self.code):
            return None
        return self.code[peek_pos]
