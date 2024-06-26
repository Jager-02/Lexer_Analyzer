from analizadorLexico import TokenType

class Node:
    def __init__(self, name, children=None):
        self.name = name
        self.children = children if children is not None else []

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.position = 0
        self.current_token = self.tokens[self.position]
        self.errors = []
        self.root = Node("ROOT")

    def advance(self):
        self.position += 1
        if self.position < len(self.tokens):
            self.current_token = self.tokens[self.position]
        else:
            self.current_token = None

    def parse(self):
        self.root.children = []
        while self.current_token is not None:
            if self.current_token.type == TokenType.ARRAY:
                self.root.children.append(self.parse_array_declaration())
            elif self.current_token.type == TokenType.IDENTIFIER:
                if self.current_token.value == "sort":
                    self.root.children.append(self.parse_sort())
                elif self.current_token.value == "save":
                    self.root.children.append(self.parse_save())
            else:
                self.errors.append((self.current_token.line, self.current_token.column, f"Unexpected token: {self.current_token.value}"))
                self.advance()
        return self.root

    def parse_array_declaration(self):
        node = Node("ArrayDeclaration")
        self.advance()
        if self.current_token.type != TokenType.IDENTIFIER:
            self.errors.append((self.current_token.line, self.current_token.column, "Expected identifier"))
            return node
        node.children.append(Node(f"IDENTIFIER({self.current_token.value})"))
        self.advance()
        if self.current_token.type != TokenType.EQUALS:
            self.errors.append((self.current_token.line, self.current_token.column, "Expected '='"))
            return node
        node.children.append(Node("EQUALS"))
        self.advance()
        if self.current_token.type != TokenType.NEW:
            self.errors.append((self.current_token.line, self.current_token.column, "Expected 'new'"))
            return node
        node.children.append(Node("NEW"))
        self.advance()
        if self.current_token.type != TokenType.ARRAY:
            self.errors.append((self.current_token.line, self.current_token.column, "Expected 'Array'"))
            return node
        node.children.append(Node("ARRAY"))
        self.advance()
        if self.current_token.type != TokenType.LIST_START:
            self.errors.append((self.current_token.line, self.current_token.column, "Expected '['"))
            return node
        node.children.append(Node("LIST_START"))
        self.advance()
        if self.current_token.type not in [TokenType.INTEGER, TokenType.DECIMAL, TokenType.STRING]:
            self.errors.append((self.current_token.line, self.current_token.column, "Expected array type"))
            return node
        node.children.append(Node(f"TYPE({self.current_token.value})"))
        self.advance()
        if self.current_token.type != TokenType.LIST_END:
            self.errors.append((self.current_token.line, self.current_token.column, "Expected ']'"))
            return node
        node.children.append(Node("LIST_END"))
        self.advance()
        if self.current_token.type != TokenType.SEMICOLON:
            self.errors.append((self.current_token.line, self.current_token.column, "Expected ';'"))
            return node
        node.children.append(Node("SEMICOLON"))
        self.advance()
        return node

    def parse_sort(self):
        node = Node("Sort")
        self.advance()
        if self.current_token.type != TokenType.IDENTIFIER:
            self.errors.append((self.current_token.line, self.current_token.column, "Expected identifier"))
            return node
        node.children.append(Node(f"IDENTIFIER({self.current_token.value})"))
        self.advance()
        if self.current_token.type != TokenType.PERIOD:
            self.errors.append((self.current_token.line, self.current_token.column, "Expected '.'"))
            return node
        node.children.append(Node("PERIOD"))
        self.advance()
        if self.current_token.type != TokenType.IDENTIFIER or self.current_token.value != "sort":
            self.errors.append((self.current_token.line, self.current_token.column, "Expected 'sort'"))
            return node
        node.children.append(Node("IDENTIFIER(sort)"))
        self.advance()
        if self.current_token.type != TokenType.LIST_START:
            self.errors.append((self.current_token.line, self.current_token.column, "Expected '('"))
            return node
        node.children.append(Node("LIST_START"))
        self.advance()
        if self.current_token.type != TokenType.BOOLEAN:
            self.errors.append((self.current_token.line, self.current_token.column, "Expected boolean"))
            return node
        node.children.append(Node(f"BOOLEAN({self.current_token.value})"))
        self.advance()
        if self.current_token.type != TokenType.LIST_END:
            self.errors.append((self.current_token.line, self.current_token.column, "Expected ')'"))
            return node
        node.children.append(Node("LIST_END"))
        self.advance()
        if self.current_token.type != TokenType.SEMICOLON:
            self.errors.append((self.current_token.line, self.current_token.column, "Expected ';'"))
            return node
        node.children.append(Node("SEMICOLON"))
        self.advance()
        return node

    def parse_save(self):
        node = Node("Save")
        self.advance()
        if self.current_token.type != TokenType.IDENTIFIER:
            self.errors.append((self.current_token.line, self.current_token.column, "Expected identifier"))
            return node
        node.children.append(Node(f"IDENTIFIER({self.current_token.value})"))
        self.advance()
        if self.current_token.type != TokenType.PERIOD:
            self.errors.append((self.current_token.line, self.current_token.column, "Expected '.'"))
            return node
        node.children.append(Node("PERIOD"))
        self.advance()
        if self.current_token.type != TokenType.IDENTIFIER or self.current_token.value != "save":
            self.errors.append((self.current_token.line, self.current_token.column, "Expected 'save'"))
            return node
        node.children.append(Node("IDENTIFIER(save)"))
        self.advance()
        if self.current_token.type != TokenType.LIST_START:
            self.errors.append((self.current_token.line, self.current_token.column, "Expected '('"))
            return node
        node.children.append(Node("LIST_START"))
        self.advance()
        if self.current_token.type != TokenType.STRING:
            self.errors.append((self.current_token.line, self.current_token.column, "Expected string"))
            return node
        node.children.append(Node(f"STRING({self.current_token.value})"))
        self.advance()
        if self.current_token.type != TokenType.LIST_END:
            self.errors.append((self.current_token.line, self.current_token.column, "Expected ')'"))
            return node
        node.children.append(Node("LIST_END"))
        self.advance()
        if self.current_token.type != TokenType.SEMICOLON:
            self.errors.append((self.current_token.line, self.current_token.column, "Expected ';'"))
            return node
        node.children.append(Node("SEMICOLON"))
        self.advance()
        return node
