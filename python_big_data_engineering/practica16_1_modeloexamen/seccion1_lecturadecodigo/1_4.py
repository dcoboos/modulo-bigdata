def cuenta_atras(n):
    if n == 0:
        return "¡Despegue!"
    return str(n) + " " + cuenta_atras(n - 1)

print(cuenta_atras(3))

'''No habría caso base, es decir, una condición para detenerse. Seguiría llamándose con 3, 2, 1, 0, -1, -2… hasta superar el límite de recursión de Python y producir: RecursionError: maximum recursion depth exceeded in comparison'''