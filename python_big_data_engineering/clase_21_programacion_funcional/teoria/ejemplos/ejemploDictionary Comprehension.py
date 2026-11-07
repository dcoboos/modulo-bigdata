# Diccionario inicial
d = {'a': 1, 'b': 2, 'c': 3, 'd': 4}

# Obtener diccionario con cada valor al cubo
d1 = {k: v ** 3 for (k, v) in d.items()}
print(d1)

# Solo los valores mayores a 3, al cubo
d2 = {k: v ** 3 for (k, v) in d.items() if v > 3}
print(d2)


# Identificar entradas pares e impares
d3 = {k: ('Even' if v % 2 == 0 else 'Odd') for (k, v) in d.items()}
print(d3)