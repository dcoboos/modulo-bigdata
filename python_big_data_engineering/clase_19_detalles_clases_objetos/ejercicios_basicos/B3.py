class PlantillaPrompt:
    def __init__(self,rol,tarea,formato_salida="texto libre"):
        self.rol=rol
        self.tarea=tarea
        self.formato_salida=formato_salida
        self.restricciones=[]

    def agregar_restriccion(self,texto):
            
        