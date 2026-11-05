class Vehiculo:
    def __init__(self,matricula,modelo,**kwargs):
        self.matricula=matricula
        self.modelo=modelo
        super().__init__(**kwargs)

    def mostrar_informacion(self):
        print("--- INFORMACIÓN DEL VEHÍCULO ---")
        print(f"MATRICULA: {self.matricula}")
        print(f"MODELO: {self.modelo}")

class SistemaGPS:
    def __init__(self,latitud,longitud,**kwargs):
        self.latitud=latitud
        self.longitud=longitud
        super().__init__(**kwargs)

    def mostrar_ubicacion(self):
        print("--- SISTEMA GPS ---")
        print(f"LATITUD: {self.latitud}")
        print(f"LONGITUD: {self.longitud}")

class SistemaConectividad:
    def __init__(self,direccion_ip,conectado,**kwargs):
        self.direccion_ip=direccion_ip
        self.conectado=conectado
        super().__init__(**kwargs)

    def mostrar_conexion(self):
        print("--- CONECTIVIDAD ---")
        print(f"DIRECCION IP: {self.direccion_ip}")
        print(f"CONECTADO: {self.conectado}")

class SistemaDiagnostico:
    def __init__(self,nivel_bateria,temperatura_motor,**kwargs):
        self.nivel_bateria=nivel_bateria
        self.temperatura_motor=temperatura_motor
        super().__init__(**kwargs)

    def mostrar_diagnostico(self):
        print("--- DIAGNÓSTICO ---")
        print(f"NIVEL BATERÍA: {self.nivel_bateria}")
        print(f"TEMPERATURA MOTOR: {self.temperatura_motor}")

class VehiculoInteligente(
    Vehiculo,
    SistemaGPS,
    SistemaConectividad,
    SistemaDiagnostico
):
    def __init__(
        self,
        matricula,
        modelo,
        latitud,
        longitud,
        direccion_ip,
        conectado,
        nivel_bateria,
        temperatura_motor,
        identificador_flota
    ):
        super().__init__(
            matricula=matricula,
            modelo=modelo,
            latitud=latitud,
            longitud=longitud,
            direccion_ip=direccion_ip,
            conectado=conectado,
            nivel_bateria=nivel_bateria,
            temperatura_motor=temperatura_motor
        )

        self.identificador_flota = identificador_flota

    def mostrar_estado_completo(self):
        self.mostrar_informacion()
        self.mostrar_ubicacion()
        self.mostrar_conexion()
        self.mostrar_diagnostico()
        print(f"IDENTIFICADOR FLOTA: {self.identificador_flota}")
        
        
        
vehiculo1=VehiculoInteligente("1234-ABC","	Tesla Model 3",40.4168,	-3.7038,"192.168.1.10",True,85,45,"FLT-001")
vehiculo2=VehiculoInteligente("5678-DEF","Mercedes eSprinter",41.3874,2.1686,"192.168.1.11",False,42,65,"FLT-002")

vehiculo1.mostrar_informacion()
vehiculo1.mostrar_ubicacion()
vehiculo1.mostrar_conexion()
vehiculo1.mostrar_diagnostico()
vehiculo1.mostrar_estado_completo()

print(VehiculoInteligente.__mro__)