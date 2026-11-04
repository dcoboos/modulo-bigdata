class Vehiculos:
    def __init__(self,color,ruedas,puertas,velocidad_maxima):
        self.color=color
        self.ruedas=ruedas
        self.puertas=puertas
        self.velocidad_maxima=velocidad_maxima

    def __str__(self):
        return f"COLOR\t {self.color}\n" \
               f"RUEDAS\t\t {self.ruedas}\n" \
               f"PUERTAS\t\t {self.puertas}\n" \
               f"VELOCIDAD MAXIMA\t {self.velocidad_maxima}\n"


class Coche(Vehiculos):
    marca=""

    def __str__(self):
        return f"COLOR\t {self.color}\n" \
                       f"RUEDAS\t\t {self.ruedas}\n" \
                       f"PUERTAS\t\t {self.puertas}\n" \
                       f"VELOCIDAD MAXIMA\t {self.velocidad_maxima}\n"\
                       f"MARCA\t {self.marca}\n"


class Camion(Vehiculos):
    tacografo:True

    def __str__(self):
        return f"COLOR\t {self.color}\n" \
                       f"RUEDAS\t\t {self.ruedas}\n" \
                       f"PUERTAS\t\t {self.puertas}\n" \
                       f"VELOCIDAD MAXIMA\t {self.velocidad_maxima}\n"\
                       f"TACOGRAFO\t {self.tacografo}\n"

class Moto(Vehiculos):
    marca_casco=""
    
    def __str__(self):
        
        return f"COLOR\t {self.color}\n" \
                           f"RUEDAS\t\t {self.ruedas}\n" \
                           f"PUERTAS\t\t {self.puertas}\n" \
                           f"VELOCIDAD MAXIMA\t {self.velocidad_maxima}\n"\
                           f"MARCA CASCO\t {self.marca_casco}\n"

coche=Coche("Azul",4,4,220)
coche.marca="SEAT"
print(coche)

camion=Camion("Blanco",6,2,100)
camion.tacografo=True
print(camion)

moto=Moto("Rojo",2,0,180)
moto.marca_casco="Yamaha"
print(moto)
        