class PlantillaPrompt:
    def __init__(self, rol, tarea, formato_salida="texto libre"):
        self.rol = rol
        self.tarea = tarea
        self.formato_salida = formato_salida
        self.restricciones = []

    def agregar_restriccion(self, texto):
        self.restricciones.append(texto)

    def construir(self, entrada):
        lineas = [
            f"Actúa como {self.rol}.",
            f"Tarea: {self.tarea}"
        ]

        if self.restricciones:
            lineas.append("Restricciones:")
            lineas.extend(self.restricciones)

        lineas.append(f"Formato de salida: {self.formato_salida}")
        lineas.append(f'Entrada: """{entrada}"""')

        return "\n".join(lineas)

    def __repr__(self):
        return (
            f"PlantillaPrompt(rol={self.rol!r}, "
            f"restricciones={len(self.restricciones)})"
        )