ciudades = ["Madrid", " madrid", "SEVILLA", "Valencia ", "sevilla", "Bilbao", "MADRID"]
ciudades_distintas = {ciudad.strip().capitalize() for ciudad in ciudades}

print(sorted(ciudades_distintas))
print("Número de ciudades distintas:", len(ciudades_distintas))
