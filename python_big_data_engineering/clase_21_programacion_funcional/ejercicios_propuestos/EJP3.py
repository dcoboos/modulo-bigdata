ejecuciones = [
    {"pipeline": "ventas", "duracion_min": 18, "registros": 12000, "estado": "ok"},
    {"pipeline": "clientes", "duracion_min": 32, "registros": 8000, "estado": "ok"},
    {"pipeline": "inventario", "duracion_min": 12, "registros": 0, "estado": "error"},
    {"pipeline": "facturas", "duracion_min": 45, "registros": 15000, "estado": "ok"},
    {"pipeline": "devoluciones", "duracion_min": 26, "registros": 4000, "estado": "ok"},
    {"pipeline": "proveedores", "duracion_min": 15, "registros": 0, "estado": "error"},
]

pedidos_por_estado=list(filter(lambda ejecucion: ejecucion["estado"]=="ok",ejecuciones))
print(f"Los pedidos completados son: {pedidos_por_estado}")

pedidos_por_minutos=list(filter(lambda ejecucion:ejecucion["duracion_min"]>25,ejecuciones))
print(f"Los pedidos que tardaron mas de 25 minutos son: {pedidos_por_minutos}")

nueva_list=list(map(lambda ejecucion: {ejecucion["pipeline"]: {"duracion_min": ejecucion["duracion_min"],"duracion_seg": ejecucion["duracion_min"] * 60, "registros": ejecucion["registros"]}}, pedidos_por_estado))
print(f"Los pedidos completados con la duracion en minutos y segundos son: {nueva_list}")

from functools import reduce

def accum(counter, item):
    return counter + item["registros"]

total = reduce(accum, pedidos_por_estado, 0)

print(f"Total de registros de los pedidos completados: {total} registros")

def accum(counter, item):
    return counter + item["duracion_min"]

total = reduce(accum, pedidos_por_estado, 0)

print(f"Total de minutos de los pedidos completados: {total} minutos")

pipelines_ordenados = sorted(
    pedidos_por_estado,
    key=lambda ejecucion: ejecucion["duracion_min"],
    reverse=True
)

for pipeline in pipelines_ordenados:
    print(pipeline)