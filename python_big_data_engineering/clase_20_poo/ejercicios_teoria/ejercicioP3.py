

class RecursoComputacional:
    def __init__(self, id_recurso, nombre, fabricante, potencia_w, horas_uso):
        self.id_recurso = id_recurso
        self.nombre = nombre
        self.fabricante = fabricante
        self.potencia_w = potencia_w
        self.horas_uso = horas_uso

    def mostrar_informacion(self):
        print(f"ID RECURSO: {self.id_recurso}")
        print(f"NOMBRE: {self.nombre}")
        print(f"FABRICANTE: {self.fabricante}")
        print(f"POTENCIA: {self.potencia_w} W")
        print(f"HORAS USO: {self.horas_uso} h")

    def calcular_consumo(self):
        calculo = (self.potencia_w * self.horas_uso) / 1000
        return calculo




class Ordenador(RecursoComputacional):
    procesador = ""
    ram_gb = 0
    sistema_operativo = ""

    def mostrar_informacion(self):
        print(f"ID RECURSO: {self.id_recurso}")
        print(f"NOMBRE: {self.nombre}")
        print(f"FABRICANTE: {self.fabricante}")
        print(f"POTENCIA: {self.potencia_w} W")
        print(f"HORAS USO: {self.horas_uso} h")
        print(f"PROCESADOR: {self.procesador}")
        print(f"RAM_GB: {self.ram_gb}")
        print(f"SISTEMA OPERATIVO: {self.sistema_operativo}")




class Servidor(RecursoComputacional):
    num_cpu = 0
    ram_gb = 0
    almacenamiento_tb = 0

    def mostrar_informacion(self):
        print(f"ID RECURSO: {self.id_recurso}")
        print(f"NOMBRE: {self.nombre}")
        print(f"FABRICANTE: {self.fabricante}")
        print(f"POTENCIA: {self.potencia_w} W")
        print(f"HORAS USO: {self.horas_uso} h")
        print(f"NUM CPU: {self.num_cpu}")
        print(f"RAM_GB: {self.ram_gb}")
        print(f"ALMACENAMIENTO: {self.almacenamiento_tb} TB")



class DispositivoEdge(RecursoComputacional):
    modelo_gpu = ""
    memoria_gpu_gb = 0
    tipo_inferencia = ""

    def mostrar_informacion(self):
        print(f"ID RECURSO: {self.id_recurso}")
        print(f"NOMBRE: {self.nombre}")
        print(f"FABRICANTE: {self.fabricante}")
        print(f"POTENCIA: {self.potencia_w} W")
        print(f"HORAS USO: {self.horas_uso} h")
        print(f"MODELO GPU: {self.modelo_gpu}")
        print(f"MEMORIA GPU: {self.memoria_gpu_gb} GB")
        print(f"TIPO INFERENCIA: {self.tipo_inferencia}")




ordenador1 = Ordenador("PC-01", "Ordenador1", "Dell", 30, 20)
ordenador1.sistema_operativo = "Windows 11"
ordenador1.ram_gb = 18
ordenador1.procesador = "Intel Core I5"

ordenador2 = Ordenador("PC-02", "Ordenador2", "HP", 50, 30)
ordenador2.sistema_operativo = "Windows 11"
ordenador2.ram_gb = 32
ordenador2.procesador = "Intel Core I7"


servidor1 = Servidor("SRV-01", "Servidor1", "HP", 70, 100)
servidor1.ram_gb = 32
servidor1.almacenamiento_tb = 120
servidor1.num_cpu = 8

servidor2 = Servidor("SRV-02", "Servidor2", "Dell", 90, 200)
servidor2.num_cpu = 12
servidor2.almacenamiento_tb = 22
servidor2.ram_gb = 36


edge1 = DispositivoEdge("EDGE-01", "Edge1", "Microsoft", 40, 20)
edge1.tipo_inferencia = "Media"
edge1.memoria_gpu_gb = 16
edge1.modelo_gpu = "Dell"

edge2 = DispositivoEdge("EDGE-02", "Edge2", "Dell", 60, 30)
edge2.tipo_inferencia = "Baja"
edge2.modelo_gpu = "HP"
edge2.memoria_gpu_gb = 16



recursos = [ordenador1,ordenador2,servidor1,servidor2,edge1,edge2]



for r in recursos:
    r.mostrar_informacion()
    print(f"CONSUMO: {r.calcular_consumo():.2f} kWh")
    print("----------------------")



consumo_total = 0

for r in recursos:
    consumo_total += r.calcular_consumo()

print(f"CONSUMO TOTAL ACUMULADO: {consumo_total:.2f} kWh")



contador_ordenadores = 0
contador_servidores = 0
contador_edge = 0

for r in recursos:
    if isinstance(r, Ordenador):
        contador_ordenadores += 1

    elif isinstance(r, Servidor):
        contador_servidores += 1

    elif isinstance(r, DispositivoEdge):
        contador_edge += 1

print(f"TOTAL ORDENADORES: {contador_ordenadores}")
print(f"TOTAL SERVIDORES: {contador_servidores}")
print(f"TOTAL DISPOSITIVOS EDGE: {contador_edge}")



mayor_consumo = recursos[0]

for r in recursos:
    if r.calcular_consumo() > mayor_consumo.calcular_consumo():
        mayor_consumo = r

print("DISPOSITIVO CON MAYOR CONSUMO:")
print(f"NOMBRE: {mayor_consumo.nombre}")
print(f"ID: {mayor_consumo.id_recurso}")
print(f"CONSUMO: {mayor_consumo.calcular_consumo():.2f} kWh")


      

                 
