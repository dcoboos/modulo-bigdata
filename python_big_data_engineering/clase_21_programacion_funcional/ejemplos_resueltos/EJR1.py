# Datos originales de servidores
registros = [
    {"servidor": "SRV01", "datacenter": "Madrid", "memoria": 8192},
    {"servidor": "SRV02", "datacenter": "Barcelona", "memoria": 16384},
    {"servidor": "SRV03", "datacenter": "Madrid", "memoria": -1024},
    {"servidor": "SRV04", "datacenter": "Valencia", "memoria": 4096},
    {"servidor": "SRV05", "datacenter": "Barcelona", "memoria": 65536},
    {"servidor": "SRV06", "datacenter": "Valencia", "memoria": 12288}
]


# 1. Función para convertir MB a GB
# Se emplea la equivalencia didáctica 1024 MB = 1 GB.
def mb_a_gb(megabytes):
    return megabytes / 1024


# 2. Función que recibe otra función como argumento
def aplicar_conversion(funcion, valor):
    return funcion(valor)


# 3. List comprehension: filtrar y transformar
memoria_gb = [
    aplicar_conversion(mb_a_gb, r["memoria"])
    for r in registros
    if 0 <= r["memoria"] <= 32768
]


# 4. Set comprehension: Data Centers únicos
datacenters = {
    r["datacenter"]
    for r in registros
    if 0 <= r["memoria"] <= 32768
}


# 5. Dictionary comprehension: servidor -> memoria GB
memoria_por_servidor = {
    r["servidor"]: aplicar_conversion(mb_a_gb, r["memoria"])
    for r in registros
    if 0 <= r["memoria"] <= 32768
}


# Resultados
print("Memoria en GB:", memoria_gb)
print("Data Centers:", sorted(datacenters))
print("Memoria por servidor:", memoria_por_servidor)