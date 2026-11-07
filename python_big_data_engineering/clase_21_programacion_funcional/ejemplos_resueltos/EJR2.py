# Datos originales
ventas = [
    {"id": 101, "categoria": "Hardware", "importe": 250},
    {"id": 102, "categoria": "Software", "importe": 80},
    {"id": 103, "categoria": "Hardware", "importe": 400},
    {"id": 104, "categoria": "Servicios", "importe": 150},
    {"id": 105, "categoria": "Software", "importe": 60},
    {"id": 106, "categoria": "Servicios", "importe": 300}
]


# 1. Función que devuelve otra función
def crear_ajustador(porcentaje):

    def ajustar(importe):
        return round(importe * (1 + porcentaje / 100), 2)

    return ajustar


# 2. Crear funciones dinámicamente
aplicar_iva = crear_ajustador(21)
aplicar_descuento = crear_ajustador(-10)


# 3. List comprehension: ventas con IVA
ventas_con_iva = [
    aplicar_iva(v["importe"])
    for v in ventas
    if v["importe"] > 100
]


# 4. Set comprehension: categorías únicas
categorias = {
    v["categoria"]
    for v in ventas
    if v["importe"] > 100
}


# 5. Dictionary comprehension: ventas con descuento
ventas_con_descuento = {
    v["id"]: aplicar_descuento(v["importe"])
    for v in ventas
    if v["importe"] > 100
}


# Resultados
print("Ventas con IVA:", ventas_con_iva)
print("Categorías:", sorted(categorias))
print("Ventas con descuento:", ventas_con_descuento)