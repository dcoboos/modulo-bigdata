precios = [8.50, 12.00, 3.20, 45.90, 19.99, 7.00]

precio_con_iva = [round(precio*1.21,2) for precio in precios if precio>10]

print(precio_con_iva)

