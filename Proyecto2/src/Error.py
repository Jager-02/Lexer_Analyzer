class Error:
    def __init__(self, tipo, descripcion, linea, columna):
        self.tipo = tipo
        self.descripcion = descripcion
        self.linea = linea
        self.columna = columna

    def __str__(self):
        return f"Error({self.tipo}, {self.descripcion}, {self.linea}, {self.columna})"

    def impError(self):
        print("TIPO:  ", self.tipo, "    DESCRIPCIÓN:  ", self.descripcion, "    LÍNEA:  ", self.linea, "   COLUMNA:  ", self.columna)

    def impHTMLError(self, acum):
        cont = """
        <tr>
            <td>{}</td>
            <td>{}</td>
            <td>{}</td>
            <td>{}</td>
            <td>{}</td>
        </tr>""".format(acum, self.tipo, self.descripcion, self.linea, self.columna)
        return cont
