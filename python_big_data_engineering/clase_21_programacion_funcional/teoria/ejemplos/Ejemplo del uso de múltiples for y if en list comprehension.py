# Aplanar una lista de listas
arr = [[1,2,3,4], [5,6,7,8], [10, 11, 12, 13]]
b = [n for ele in arr for n in ele]  # una forma
print(b)


# Generar todas las combinaciones únicas de 1, 2 y 3
a = [(i, j, k) for i in [1,2,3] for j in [1,2,3] for k in [1, 2, 3] if i != j and j != k and k != i]
print(a)