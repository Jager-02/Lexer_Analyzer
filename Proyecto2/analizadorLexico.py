from enum import Enum, auto

class TokenType(Enum):
    IDENTIFIER = auto()
    STRING = auto()
    COLON = auto()
    COMMA = auto()
    ARROW = auto()
    LIST_START = auto()
    LIST_END = auto()
    DICT_START = auto()
    DICT_END = auto()
    GREATER_THAN = auto()
    SEMICOLON = auto()
    SEPARATOR = auto()
    ARRAY = auto()
    NEW = auto()
    SORT = auto()
    SAVE = auto()
    TRUE = auto()
    FALSE = auto()
    INTEGER = auto()
    DECIMAL = auto()
    UNKNOWN = auto()
    EOF = auto()

class Token:
    def __init__(self, type, value, line, column):
        self.type = type
        self.value = value
        self.line = line
        self.column = column

    def __repr__(self):
        return f'Token({self.type}, {repr(self.value)}, {self.line}, {self.column})'

class Lexer:
    def __init__(self, content):
        self.content = content
        self.position = 0
        self.line = 1
        self.column = 1
        self.current_char = self.content[self.position]
        self.tokens = []
        self.errors = []

    def advance(self):
        if self.current_char == '\n':
            self.line += 1
            self.column = 0
        self.position += 1
        self.column += 1
        if self.position < len(self.content):
            self.current_char = self.content[self.position]
        else:
            self.current_char = None

    def peek(self, steps=1):
        peek_pos = self.position + steps
        if peek_pos < len(self.content):
            return self.content[peek_pos]
        return None

    def add_token(self, type, value=None):
        self.tokens.append(Token(type, value if value is not None else type.name, self.line, self.column))

    def tokenize(self):
        while self.current_char is not None:
            if self.current_char.isspace():
                self.advance()
            elif self.current_char.isalpha():
                self.tokenize_identifier()
            elif self.current_char.isdigit():
                self.tokenize_number()
            elif self.current_char == "'":
                self.tokenize_string()
            elif self.current_char == ':':
                self.add_token(TokenType.COLON, self.current_char)
                self.advance()
            elif self.current_char == ',':
                self.add_token(TokenType.COMMA, self.current_char)
                self.advance()
            elif self.current_char == '-' and self.peek() == '>':
                self.advance()
                self.advance()
                self.add_token(TokenType.ARROW, '->')
            elif self.current_char == '[':
                self.add_token(TokenType.LIST_START, self.current_char)
                self.advance()
            elif self.current_char == ']':
                self.add_token(TokenType.LIST_END, self.current_char)
                self.advance()
            elif self.current_char == '{':
                self.add_token(TokenType.DICT_START, self.current_char)
                self.advance()
            elif self.current_char == '}':
                self.add_token(TokenType.DICT_END, self.current_char)
                self.advance()
            elif self.current_char == '>':
                self.add_token(TokenType.GREATER_THAN, self.current_char)
                self.advance()
            elif self.current_char == ';':
                self.add_token(TokenType.SEMICOLON, self.current_char)
                self.advance()
            elif self.current_char == '.' and self.peek() == '.' and self.peek(2) == '.':
                self.advance()
                self.advance()
                self.advance()
                self.add_token(TokenType.SEPARATOR, '...')
            else:
                self.errors.append((self.line, self.column, self.current_char))
                self.advance()
        self.add_token(TokenType.EOF, 'EOF')
        return self.tokens

    def tokenize_identifier(self):
        result = ''
        while self.current_char is not None and self.current_char.isalnum():
            result += self.current_char
            self.advance()
        if result == "Array":
            self.add_token(TokenType.ARRAY, result)
        elif result == "new":
            self.add_token(TokenType.NEW, result)
        elif result == "sort":
            self.add_token(TokenType.SORT, result)
        elif result == "save":
            self.add_token(TokenType.SAVE, result)
        elif result == "true":
            self.add_token(TokenType.TRUE, result)
        elif result == "false":
            self.add_token(TokenType.FALSE, result)
        else:
            self.add_token(TokenType.IDENTIFIER, result)

    def tokenize_number(self):
        result = ''
        while self.current_char is not None and (self.current_char.isdigit() or self.current_char == '.'):
            result += self.current_char
            self.advance()
        if '.' in result:
            self.add_token(TokenType.DECIMAL, result)
        else:
            self.add_token(TokenType.INTEGER, result)

    def tokenize_string(self):
        result = ''
        self.advance()
        while self.current_char is not None and self.current_char != "'":
            result += self.current_char
            self.advance()
        if self.current_char == "'":
            self.advance()
            self.add_token(TokenType.STRING, result)
        else:
            self.errors.append((self.line, self.column, "Unterminated string"))
