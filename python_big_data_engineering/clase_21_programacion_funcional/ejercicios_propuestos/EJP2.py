pedidos = [
    {"pedido_id": "P001", "cliente": "Ana", "importe": 120.0, "estado": "completado"},
    {"pedido_id": "P002", "cliente": "Luis", "importe": 80.0, "estado": "pendiente"},
    {"pedido_id": "P003", "cliente": "Marta", "importe": 250.0, "estado": "completado"},
    {"pedido_id": "P004", "cliente": "Pedro", "importe": 60.0, "estado": "cancelado"},
    {"pedido_id": "P005", "cliente": "Lucía", "importe": 150.0, "estado": "completado"},
]

pedidos_completados=list(filter(lambda pedido: pedido["estado"]=="completado",pedidos))
print(f"Los pedidos completados son: {pedidos_completados}")



diccionario_pedidos_importe_final=list(map(lambda pedido:{pedido["pedido_id"]:{ "cliente": pedido["cliente"], "importe": pedido["importe"] * 1.21 }}, pedidos_completados))

print(f"Los pedidos completados con el importe final son: {diccionario_pedidos_importe_final}")

from functools import reduce

def accum(counter, item):
    datos_pedido = list(item.values())[0]
    return counter + datos_pedido["importe"]

total = reduce(accum, diccionario_pedidos_importe_final, 0)

print(f"Total de pedidos completados: {total:.2f} €")

estado=map(lambda importe: "Alto" if importe>=200 else "Normal", [list(pedido.values())[0]["importe"] for pedido in diccionario_pedidos_importe_final])
print(f"El estado de los pedidos completados es: {list(estado)}")