class Token:
    def __init__(self, lexema, tipo, linea, columna):
        self.lexema = lexema
        self.tipo = tipo
        self.linea = linea
        self.columna = columna

    def __str__(self):
        return f"Token({self.lexema}, {self.tipo}, {self.linea}, {self.columna})"

    def impToken(self):
        print("LEXEMA:      ", self.lexema, "     TIPO:  ", self.tipo, "       LÍNEA:  ", self.linea, " COLUMNA:  ", self.columna)

    def impHTMLToken(self, acum):
        cont = """
        <tr>
            <td>{}</td>
            <td>{}</td>
            <td>{}</td>
            <td>{}</td>
            <td>{}</td>
        </tr>""".format(acum, self.lexema, self.tipo, self.linea, self.columna)
        return cont

    def savedata(self):
        return self.tipo
