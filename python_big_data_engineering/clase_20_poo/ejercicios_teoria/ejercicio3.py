class DispositivoIoT:
    def __init__(self,device_id, nombre, ubicacion,valor,unidad):
        self.device_id=device_id
        self.nombre=nombre
        self.ubicacion=ubicacion
        self.valor=valor
        self.unidad=unidad

    def mostrar_informacion(self):
        print(f"Devide Id: {self.device_id}")
        print(f"Nombre: {self.nombre}")
        print(f"Ubicacion: {self.ubicacion}")
        print(f"Valor: {self.valor}")
        print(f"Unidad: {self.unidad}")

class SensorHumedad(DispositivoIoT):
    profundidad=0
    calibracion=""

    def mostrar_informacion(self):
        print(f"Devide Id: {self.device_id}")
        print(f"Nombre: {self.nombre}")
        print(f"Ubicacion: {self.ubicacion}")
        print(f"Valor: {self.valor}")
        print(f"Unidad: {self.unidad}")
        print(f"Profundidad: {self.profundidad}")
        print(f"Calibracion: {self.calibracion}")

class SensorTemperatura(DispositivoIoT):
    altitud=0
    precision=0

    def mostrar_informacion(self):
        print(f"Devide Id: {self.device_id}")
        print(f"Nombre: {self.nombre}")
        print(f"Ubicacion: {self.ubicacion}")
        print(f"Valor: {self.valor}")
        print(f"Unidad: {self.unidad}")
        print(f"Altitud: {self.altitud}")
        print(f"Precision: {self.precision}")

class SensorViento(DispositivoIoT):
    orientacion=""
    velocidad_maxima=0

    def mostrar_informacion(self):
            print(f"Devide Id: {self.device_id}")
            print(f"Nombre: {self.nombre}")
            print(f"Ubicacion: {self.ubicacion}")
            print(f"Valor: {self.valor}")
            print(f"Unidad: {self.unidad}")
            print(f"Orientacion: {self.orientacion}")
            print(f"Velocidad Maxima: {self.velocidad_maxima}")

class SensorTanque(DispositivoIoT):
    capacidad=0
    nivel_bateria=0

    def mostrar_informacion(self):
                print(f"Devide Id: {self.device_id}")
                print(f"Nombre: {self.nombre}")
                print(f"Ubicacion: {self.ubicacion}")
                print(f"Valor: {self.valor}")
                print(f"Unidad: {self.unidad}")
                print(f"Capacidad: {self.capacidad}")
                print(f"Nivel Bateria: {self.nivel_bateria}")


sensor1=SensorHumedad("DEV001","Sensor de suelo","Parcela A",26,"/")
sensor1.calibracion="Automática"
sensor1.profundidad=30
sensor2=SensorHumedad("DEV002","Sensor de suelo","Parcela B",28,"/")
sensor2.calibracion="Automática"
sensor2.profundidad=32

sensor3=SensorTemperatura("DEV003","Sensor de temperatura","Parcela C",22,"ºC")
sensor3.precision=0.5
sensor3.altitud=1

sensor4=SensorTemperatura("DEV004","Sensor de temperatura","Parcela D",25,"ºC")
sensor4.precision=0.7
sensor4.altitud=2

sensor5=SensorViento("DEV005","Sensor de viento","Parcela E",120,"km/h")
sensor5.orientacion="Norte"
sensor5.velocidad_maxima=180
sensor6=SensorViento("DEV006","Sensor de viento","Parcela F",80,"km/h")
sensor6.orientacion="Sur"
sensor6.velocidad_maxima=120

sensor7=SensorTanque("DEV007","Sensor de tanque","Parcela G",75,"%")
sensor7.nivel_bateria=90
sensor7.capacidad=5000
sensor8=SensorTanque("DEV008","Sensor de tanque","Parcela H",80,"%")
sensor8.nivel_bateria=85
sensor8.capacidad=6000

sensores=[sensor1,sensor2,sensor3,sensor4,sensor5,sensor6,sensor7,sensor8]

for s in sensores:
    s.mostrar_informacion()
    if isinstance(s,SensorTanque):
     print(f"Categoria: {s.nombre}")
    elif isinstance(s,SensorViento):
     print(f"Categoria: {s.nombre}")
    elif isinstance(s,SensorTemperatura):
        print(f"Categoria: {s.nombre}")
    elif isinstance (s,SensorHumedad):
        print(f"Categoria: {s.nombre}")

    print("--------------------------")
