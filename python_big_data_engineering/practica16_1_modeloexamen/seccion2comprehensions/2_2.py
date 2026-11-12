pesos = [0.5, 3.2, 12.0, 1.1, 25.4, 7.8]

filtrar=["LIGERO" if peso<=5 else "PESADO" for peso in pesos]
print(filtrar)
cuenta=filtrar.count("PESADO")
print(f"Hay {cuenta} paquetes pesados")