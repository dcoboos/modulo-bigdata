class Envio:
    def __init__(self, envio_id, destino, peso):
        self.envio_id = envio_id
        self.destino = destino
        self.peso = peso

    def calcular_coste(self):
        return self.peso * 2

    def mostrar_informacion(self):
        return f"ID: {self.envio_id}, Destino: {self.destino}, Peso: {self.peso} kg"

class EnvioNacional(Envio):

    def calcular_coste(self):
        return super().calcular_coste()+3  

class EnvioInternacional(Envio):

    def calcular_coste(self):
        return super().calcular_coste()+15 

class EnvioUrgente(Envio):

    def calcular_coste(self):
        return (super().calcular_coste())*1.5 

# Ejecuta este bloque después de definir las cuatro clases.
envios = [
    EnvioNacional("E01","Madrid", 2),
    EnvioInternacional("E02","París", 3),
    EnvioUrgente("E03","Sevilla", 4),
    EnvioNacional("E04","Valencia", 5),
    EnvioInternacional("E05","Roma", 1),
    EnvioUrgente("E06","Bilbao", 2),
    EnvioNacional("E07","Málaga", 1),
]

for envio in envios:
    print(envio.mostrar_informacion())
    print("Coste del envío:", envio.calcular_coste())
    print()


envios_caros=[envio.mostrar_informacion() for envio in envios if envio.calcular_coste()>10]
print(f"Los envios mas caros son: {envios_caros}")

tipos_envio={type(objeto).__name__ for objeto in envios}
print(f"Los tipos de envio son: {tipos_envio}")

costes_por_envio={envio.envio_id: envio.calcular_coste() for envio in envios}

print(f"Los costes por envio son: {costes_por_envio}")


def aplicar_operacion(funcion, valor):

    return funcion(valor)

def redondear_euros(importe):
    return round(importe, 2)

print(F"Los costes por envio redondeados son: {aplicar_operacion(redondear_euros,12.345)}")


def crear_descuento(porcentaje):

    def aplicar_descuento(importe):
        return round(importe * (1 - porcentaje / 100), 2)

    return aplicar_descuento


descontar_10 = crear_descuento(10)
print(descontar_10(100))  # 90.0

costes_con_descuento = {envio.envio_id : crear_descuento(10)(envio.calcular_coste()) for envio in envios if envio.calcular_coste()>=12 }

print(f"Los costes con descuento son: {costes_con_descuento}")


coste_por_envio={envio.envio_id:envio.calcular_coste() for envio in envios}

for envio_id,coste in coste_por_envio.items():
    print(f"El coste del envio {envio_id} es: {coste}")

print(f"Los envios mas caros son: {envios_caros}")

print(f"Los tipos de envio son: {tipos_envio}")

print(f"Los costes por envio son: {costes_por_envio}")

print(f"Los costes con descuento son: {costes_con_descuento}")