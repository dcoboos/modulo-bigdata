# Generar 20 números aleatorios en el rango de 10 a 100
import random
a = [random.randint(10, 100) for n in range(20)]
print(a)

# Generar cuadrado y cubo de todos
# los números entre 0 y 10
a = [(x, x**2, x**3) for x in range(10)]
print(a)

# Convertir una lista de strings a una lista de enteros
a = [int(x) for x in ['10', '20', '30', '40']]
print(a)