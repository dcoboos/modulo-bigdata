class Dispositivo:
    def ejecutar(self):
        print("4. Dispositivo: funcionamiento básico")


class Sensor(Dispositivo):
    def ejecutar(self):
        print("2. Sensor: obtener mediciones")
        super().ejecutar()


class Conectividad(Dispositivo):
    def ejecutar(self):
        print("3. Conectividad: enviar datos a la nube")
        super().ejecutar()


class SensorInteligente(Sensor, Conectividad):
    def ejecutar(self):
        print("1. SensorInteligente: iniciar operación")
        super().ejecutar()


# Crear objeto
sensor = SensorInteligente()

# Ejecutar
sensor.ejecutar()