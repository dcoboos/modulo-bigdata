class Tienda:
    total_tiendas = 0

    def __init__(self, nombre):
        self.nombre = nombre
        Tienda.total_tiendas += 1

t1 = Tienda("Centro")
t2 = Tienda("Norte")
t1.total_tiendas = 10

print(Tienda.total_tiendas, t1.total_tiendas, t2.total_tiendas)

'''  
| Expresión | Valor | De dónde lo obtiene |
| --- | --- | --- |
| `Tienda.total_tiendas` | `2` | De la clase |
| `t1.total_tiendas` | `10` | Del propio objeto `t1` |
| `t2.total_tiendas` | `2` | De la clase, porque `t2` no tiene uno propio |

'''


