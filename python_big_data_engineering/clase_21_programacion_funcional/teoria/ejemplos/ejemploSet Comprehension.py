# Generar un conjunto con los cuadrados de números del 0 al 9
a = {x**2 for x in range(10)}
print(a)

# De un conjunto, eliminar todos los números entre 20 y 50
a = {num for num in a if num > 20 and num < 50}
print(a)