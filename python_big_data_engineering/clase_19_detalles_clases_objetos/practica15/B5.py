class Climatizador:
    TEMP_MIN = 18
    TEMP_MAX = 27

    def __init__(self, sala, consigna):
        self.sala = sala
        self.__consigna = self._limitar(consigna)
        self._historial = [self.__consigna]

    def _limitar(self, valor):
        if valor < self.TEMP_MIN:
            return self.TEMP_MIN
        elif valor > self.TEMP_MAX:
            return self.TEMP_MAX
        return valor

    def ajustar(self, grados):
        self.__consigna = self._limitar(self.__consigna + grados)
        self._historial.append(self.__consigna)
        return self.__consigna

    def consigna(self):
        return self.__consigna

    def __str__(self):
        cambios = len(self._historial) - 1
        return f"Sala {self.sala} · {self.__consigna} °C · {cambios} cambios"


# Código de prueba
sala_a = Climatizador("A", 22)
sala_b = Climatizador("B", 31)

print(sala_a.ajustar(-3), sala_a.ajustar(-4), sala_a.ajustar(6))
print(sala_a)
print(sala_b)
print(sala_a._historial)
print(vars(sala_b))
print(hasattr(sala_a, "__consigna"), hasattr(sala_a, "_Climatizador__consigna"))

# hasattr(sala_a, "__consigna") devuelve False porque Python transforma
# el nombre __consigna en _Climatizador__consigna (name mangling).
# Esto evita accesos y modificaciones accidentales, pero no impide
# acceder al atributo si se utiliza explícitamente el nombre transformado.