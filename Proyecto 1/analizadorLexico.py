import re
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
    UNKNOWN = auto()
    EOF = auto()

class Token:
    def __init__(self, type, value):
        self.type = type
        self.value = value

class Lexer:
    def __init__(self, content):
        self.content = content
        self.position = 0
        self.current_char = self.content[self.position]
        self.tokens = []
        self.errors = []

    def advance(self):
        self.position += 1
        if self.position < len(self.content):
            self.current_char = self.content[self.position]
        else:
            self.current_char = None

    def add_token(self, type, value=None):
        self.tokens.append((type, value if value is not None else type.name))

    def tokenize(self):
        while self.current_char is not None:
            if self.current_char.isspace():
                self.advance()
            elif self.current_char.isalpha():
                self.tokenize_identifier()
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
                self.errors.append((self.position, self.current_char))
                self.advance()

        self.add_token(TokenType.EOF, 'EOF')
        return self.tokens

    def tokenize_identifier(self):
        result = ''
        while self.current_char is not None and self.current_char.isalnum():
            result += self.current_char
            self.advance()
        self.add_token(TokenType.IDENTIFIER, result)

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
            self.errors.append((self.position, "Unterminated string"))

    def peek(self, steps=1):
        peek_pos = self.position + steps
        if peek_pos < len(self.content):
            return self.content[peek_pos]
        return None
