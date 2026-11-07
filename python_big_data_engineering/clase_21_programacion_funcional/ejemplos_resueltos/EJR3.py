# 1. Clase que representa una ejecución de un pipeline
class EjecucionPipeline:
    def __init__(self, id_ejecucion, pipeline, duracion, registros, estado):
        self.id_ejecucion = id_ejecucion
        self.pipeline = pipeline
        self.duracion = duracion
        self.registros = registros
        self.estado = estado

    def velocidad(self):
        """Devuelve los registros procesados por minuto."""
        return self.registros / self.duracion


# 2. Creación de objetos
ejecuciones = [
    EjecucionPipeline("E01", "Ventas", 5, 10000, "OK"),
    EjecucionPipeline("E02", "Inventario", 4, 6000, "OK"),
    EjecucionPipeline("E03", "Clientes", 6, 9000, "ERROR"),
    EjecucionPipeline("E04", "Ventas", 8, 12000, "OK"),
    EjecucionPipeline("E05", "Clientes", 3, 7500, "OK"),
    EjecucionPipeline("E06", "Inventario", 2, 2000, "ERROR")
]


# 3. Función de orden superior: recibe otra función
def aplicar(funcion, objeto):
    return funcion(objeto)


# 4. List comprehension + función como argumento
# Resultado: velocidades de ejecuciones correctas
velocidades = [
    aplicar(lambda ejecucion: ejecucion.velocidad(), e)
    for e in ejecuciones
    if e.estado == "OK"
]


# 5. Set comprehension: nombres sin duplicados
pipelines_correctos = {
    e.pipeline
    for e in ejecuciones
    if e.estado == "OK"
}


# 6. Dictionary comprehension: ID -> registros procesados
registros_por_ejecucion = {
    e.id_ejecucion: e.registros
    for e in ejecuciones
    if e.estado == "OK"
}


# 7. Función que devuelve otra función (closure)
def crear_filtro_velocidad(minima):
    def cumple(ejecucion):
        return ejecucion.velocidad() >= minima
    return cumple


# Crear una función para identificar ejecuciones rápidas
es_rapida = crear_filtro_velocidad(1800)

# List comprehension + función devuelta por otra función
ids_rapidos = [
    e.id_ejecucion
    for e in ejecuciones
    if e.estado == "OK" and es_rapida(e)
]


# Resultados
print("Velocidades (registros/min):", velocidades)
print("Pipelines correctos:", sorted(pipelines_correctos))
print("Registros por ejecución:", registros_por_ejecucion)
print("Ejecuciones rápidas (>= 1800 registros/min):", ids_rapidos)