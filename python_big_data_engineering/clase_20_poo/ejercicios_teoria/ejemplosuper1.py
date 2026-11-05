class Vehiculo:
    def iniciar(self):
        print("Vehículo preparado")


class Motor(Vehiculo):
    def iniciar(self):
        print("Motor arrancado")
        super().iniciar()


class Luces(Vehiculo):
    def iniciar(self):
        print("Luces encendidas")
        super().iniciar()


class Coche(Motor, Luces):
    def iniciar(self):
        print("Iniciando coche")
        super().iniciar()


# Crear objeto
coche = Coche()

# Ejecutar método
coche.iniciar()