class ArchivoDatos:
    def __init__(self,nombre,tamano):
        self.nombre=nombre
        self.tamano=tamano

    def mostrar_informacion(self):
        print(f"NOMBRE: {self.nombre}")
        print(f"TAMAÑO: {self.tamano}")

    def procesar(self):
        print("Proceso genérico de archivo")


class ArchivoCSV(ArchivoDatos):
    def procesar(self):
        print("Lee registros separados por comas y los transforma en filas.")

class ArchivoJSON(ArchivoDatos):
    def procesar(self):
        print("Interpreta objetos JSON y extrae sus propiedades.")

class ArchivoTXT(ArchivoDatos):
    def procesar(self):
        print("Lee las líneas de texto y realiza una limpieza básica.")

archivo1 = ArchivoCSV("ventas.csv", 15)
archivo2 = ArchivoJSON("sensores.json", 8)
archivo3 = ArchivoTXT("logs.txt", 25)

def ejecutar_procesamiento(archivo):
    archivo.mostrar_informacion()
    archivo.procesar()

lista = [archivo1,archivo2,archivo3]

for l in lista:
    print("##### PRIMER RECORRIDO #######")
    ejecutar_procesamiento(l)

class ArchivoXML(ArchivoDatos):

    def procesar(self):
        print("Procesando archivo XML: configuracion.xml /n" \
        "Analizando etiquetas y atributos XML...")

archivo4=ArchivoXML("nuevo.xml",30)
lista.append(archivo4)

for l in lista:
    print("##### SEGUNDO RECORRIDO #######")
    ejecutar_procesamiento(l)