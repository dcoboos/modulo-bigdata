# Generar una lista de números pares en el rango de 10 a 30
a = [n for n in range(10, 30) if n % 2 == 0]
print(a)

# De una lista, eliminar todos los números con valor entre 20 y 50
a = [num for num in a if num < 20 or num > 50]
print(a)