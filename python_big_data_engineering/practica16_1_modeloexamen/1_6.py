class Tarjeta:
    def __init__(self):
        self.titular = "Ana"
        self._saldo = 500
        self.__pin = 1234

t = Tarjeta()
print(t.titular)        # Línea A
print(t._saldo)         # Línea B
print(t._Tarjeta__pin)  # Línea C
print(t.__pin)          # Línea D

'''¿Que lineas de código imprimen correctamente el valor de los atributos y cuáles no? ¿Por qué?'''

'''
- titular es un atributo público.
- _saldo indica uso interno por convención, pero Python permite acceder desde fuera.
- __pin se transforma internamente en _Tarjeta__pin (name mangling). Por eso funciona la línea C.
- La línea D busca un atributo llamado literalmente __pin, que no existe con ese nombre.'''