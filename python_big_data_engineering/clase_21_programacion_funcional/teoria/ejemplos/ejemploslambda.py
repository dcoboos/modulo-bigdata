def cubo(a):
    return a**3

b = cubo
print(b(8))

'''misma funcionalidad que la anterior pero con lambda'''
cubo = lambda a: a**3

b = cubo
print(b(8))

'''otra forma de usar lambda, en este caso para calcular el promedio de tres numeros'''
def promedio(x, y, z):
    return (x + y + z) / 3

print(promedio(2, 4, 11))


promedio = lambda x, y, z: (x + y + z) / 3

print(promedio(2, 4, 11))

'''También pueden ser pasadas directamente al print()'''

print((lambda x, y, z: (x + y + z) / 3)(2, 4, 11))

'''Función que recibe nombre y apellido para imprimirlo'''

def nomb_comp(Nombre, Apellido):
    return f'El nombre completo es: {Nombre} {Apellido}'

x = nomb_comp
print(x('Nicolás', 'Pérez'))


nomb_comp = lambda Nombre, Apellido: f'El nombre completo es: {Nombre} {Apellido}'

t = nomb_comp('Nicolás', 'Pérez')
print(t)


'''Los datos tipos contenedores (listas, tuplas, entre otros) también pueden pasarse a una función lambda. Por ejemplo, una función lambda que calcula la media de los números de una lista puede pasarse a la función print():'''

lista_1 = [1, 2, 3, 4, 5]
print((lambda L1: sum(L1)/len(L1))(lista_1))

'''Otro ejemplo, podemos pasar una función lambda a la función built-in llamada sorted() para ordenar un diccionario por valores:'''

d = {'Aceite': 230, 'Pan': 150, 'Salmón': 175, 'Jamón': 35}
d1 = sorted(d.items(), key = lambda a: a[1])
print(d1)