# 📋Clase 21 - Programación funcional

# Sesión 1 - Introd a la Programación Funcional

# ¿Qué son las comprehensions?

> 💡
- Las **comprehensions** ofrecen una forma fácil y compacta de crear **listas, conjuntos y diccionarios**.
- Una comprehension funciona **recorriendo o iterando** sobre elementos y **asignándolos a un contenedor** como lista, conjunto o diccionario.
- Este contenedor **no puede ser una tupla**, ya que al ser inmutable no puede recibir asignaciones.

---

## List Comprehension (Comprensión de listas)

- Una comprensión de lista consiste en **corchetes** que contienen una **expresión** seguida de una cláusula `for`, y cero o más cláusulas `for` o `if`.
- La forma general de una comprensión de lista es:
```python
lst = [expresión for var in secuencia [opcional for and/or if]]
```

---

![Imagen](images/clase-21-programacion-funcional/image-001.png)

---

![Imagen](images/clase-21-programacion-funcional/image-002.png)

---

## Ejemplos de list comprehension:

```python
# Generar 20 números aleatorios en el rango de 10 a 100
import random
a = [random.randint(10, 100) for n in range(20)]
```

```python
[63, 19, 53, 95, 84, 37, 22, 32, 67, 34, 93, 35, 20, 97, 35, 49, 62, 51, 93, 15]

```
---

```python
# Generar cuadrado y cubo de todos
# los números entre 0 y 10
a = [(x, x**2, x**3) for x in range(10)]
print(a)
```

```python
[(0, 0, 0), (1, 1, 1), (2, 4, 8), (3, 9, 27), (4, 16, 64), (5, 25, 125), (6, 36, 216), (7, 49, 343), (8, 64, 512), (9, 81, 729)]
```

---

```python
# Convertir una lista de strings a una lista de enteros
a = [int(x) for x in ['10', '20', '30', '40']]
print(a)
```

```python
[10, 20, 30, 40]
```

---

### Ejemplos del uso de if en list comprehension:

```python
# Generar una lista de números pares en el rango de 10 a 30
a = [n for n in range(10, 30) if n % 2 == 0]
print(a)
```

```python
[10, 12, 14, 16, 18, 20, 22, 24, 26, 28]
```

---

```python
# De una lista, eliminar todos los números con valor entre 20 y 50
a = [num for num in a if num < 20 or num > 50]
print(a)
```

```python
[10, 12, 14, 16, 18]
```

---

### Ejemplo del uso de if-else en list comprehension:

```python
# Cuando se usan if-else, se colocan antes del for
# Reemplazar una vocal en una cadena con !
a = ['!' if alphabet in 'aeiou' else alphabet for alphabet in 'Technical']
print(a)
```

```python
['T', '!', 'c', 'h', 'n', '!', 'c', '!', 'l']
```

---

### Ejemplo del uso de múltiples for y if en list comprehension:

```python
# Aplanar una lista de listas
arr = [[1,2,3,4], [5,6,7,8], [10, 11, 12, 13]]
b = [n for ele in arr for n in ele]  # una forma
```

```python
[1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13]
```

---

```python
# * puede usarse para desempaquetar una lista
c = [*arr[0], *arr[1], *arr[2]]  # otra forma
```

```python
[1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13]
```

---

### Nota la diferencia entre for anidado en list comprehension y comprensión anidada:

```python
# Produce [4, 5, 6, 5, 6, 7, 6, 7, 8]. Usa for anidado
lst = [a + b for a in [1, 2, 3] for b in [3, 4, 5]]
print(lst)
```

```python
[4, 5, 6, 5, 6, 7, 6, 7, 8]
```

---

```python
# Produce [[4, 5, 6], [5, 6, 7], [6, 7, 8]]. Usa comprensión anidada
lst = [[a + b for a in [1, 2, 3]] for b in [3, 4, 5]]
print(lst)
```

```python
[[4, 5, 6], [5, 6, 7], [6, 7, 8]]
```

> Piensa en el primer for como bucle externo y el segundo como bucle interno.

---

## Ejemplo del uso de múltiples for y if en list comprehension:

```python
# Generar todas las combinaciones únicas de 1, 2 y 3
a = [(i, j, k) for i in [1,2,3] for j in [1,2,3] for k in [1, 2, 3] if i != j and j != k and k != i]
```

```python
[(1, 2, 3), (1, 3, 2), (2, 1, 3), (2, 3, 1), (3, 1, 2), (3, 2, 1)]
```

---

# 🔹 **Set Comprehension (Comprensión de conjuntos)**

>
- Al igual que las **list comprehensions**, las **set comprehensions** ofrecen una forma fácil de crear **conjuntos**.
- Consisten en **llaves** `{}` que contienen una **expresión** seguida de una cláusula `for`, y opcionalmente más `for` o `if`.

Sintaxis general:
```python
s = {expresión for var in secuencia [if condición] [for ...]}
```

---

### ✅ **Ejemplos de set comprehension**

```python
# Generar un conjunto con los cuadrados de números del 0 al 9
a = {x**2 for x in range(10)}
# → {0, 1, 4, 9, 16, 25, 36, 49, 64, 81}
```

```python
{0, 1, 64, 4, 36, 9, 16, 49, 81, 25}
```

---

```python
# De un conjunto, eliminar todos los números entre 20 y 50
a = {num for num in a if num > 20 and num < 50}
```

```python
{49, 36, 25}
```

---

# 🔹 **Dictionary Comprehension (Comprensión de diccionarios)**

>
- Permite crear **diccionarios** de forma compacta a partir de iterables.
- Usa **llaves** {} y la sintaxis: {clave: valor for (clave, valor) in iterable}

Sintaxis General

```python
dict_var = {clave: valor for (clave, valor) in diccionario.items()}
```

---

### ✅ Ejemplos de dictionary comprehension

```python
# Diccionario inicial
d = {'a': 1, 'b': 2, 'c': 3, 'd': 4}
```

```python
# Obtener diccionario con cada valor al cubo
d1 = {k: v ** 3 for (k, v) in d.items()}
print(d1)
```

```python
{'a': 1, 'b': 8, 'c': 27, 'd': 64}
```

---

```python
# Solo los valores mayores a 3, al cubo
d2 = {k: v ** 3 for (k, v) in d.items() if v > 3}
print(d2)

```

```python
{'d': 64}
```

---

```python
# Identificar entradas pares e impares
d3 = {k: ('Even' if v % 2 == 0 else 'Odd') for (k, v) in d.items()}
print(d3)
```

```python
{'a': 'Odd', 'b': 'Even', 'c': 'Odd', 'd': 'Even'}
```

---

#  Programación Funcional

> 💡 En la programación funcional, un problema se trata como la evaluación de una o más funciones. Por lo tanto, un problema dado se descompone en un conjunto de funciones. Estas funciones proporcionan la principal fuente de lógica en el programa.

---

## Funciones como Valores de Primera Clase

> Python facilita la programación funcional al tratar las funciones como valores de datos "de primera clase". Esto significa que: las funciones pueden asignarse a variables y luego llamarse usando estas variables.

---

```python
def saludar():
    print("¡Hola!")

# Asignamos la función a una variable
mi_funcion = saludar()
```

```python
¡Hola!
```

---

Las funciones pueden pasarse como argumentos a funciones y devolverse desde funciones. 

```python
def aplicar(funcion, valor):
    return funcion(valor)

def cuadrado(x):
    return x * x
```

**Pasamos la función `cuadrado` como argumento**

```python
resultado = aplicar(cuadrado, 5)
```

```python
25
```

---

### Función que devuelve otra función

```python
def crear_multiplicador(n):
    def multiplicar(x):
        return x * n
    return multiplicar
```

```python
duplicar = crear_multiplicador(2)
print(duplicar(10))
```

```python
20
```

---

```python
triplicar = crear_multiplicador(3)
print(triplicar(30))
```

```python
90
```

---

> Las funciones pueden construirse en tiempo de ejecución, de la misma manera que se pueden construir listas, tuplas, etc. Creamos funciones dentro de otra función, en tiempo de ejecución

```python
def construir_funcion_operacion(operador):
    def sumar(x, y):
        return x + y

    def restar(x, y):
        return x - y

    if operador == 'sumar':
        return sumar
    elif operador == 'restar':
        return restar
    else:
        raise ValueError("Operador no soportado")

```

Usamos la función para crear otra función en tiempo de ejecución

```python
operacion = construir_funcion_operacion('restar')
print(operacion(10, 4))
```

```python
6
```

---

```python
otra_operacion = construir_funcion_operacion('sumar')
print(otra_operacion(3, 7))
```

```python
10
```

---

# Ejemplo resuelto 1. Procesamiento de registros de servidores en un Data Center

## Enunciado

> 📖 Una empresa tecnológica administra varios **Data Centers** que disponen de servidores encargados de ejecutar aplicaciones y procesar grandes volúmenes de datos.
Cada servidor genera registros que contienen información sobre el consumo de memoria RAM, expresado en megabytes (MB).

El equipo de Ingeniería de Datos necesita procesar estos registros para identificar los consumos válidos y transformar sus valores a gigabytes (GB).

Se necesita desarrollar un programa que permita:

1. Crear una función que convierta el consumo de memoria de MB a GB.
2. Crear una función genérica que reciba otra función como argumento y la aplique a un valor.
3. Utilizar **list comprehension** para seleccionar registros válidos y convertir el consumo a GB.
4. Utilizar **set comprehension** para identificar los Data Centers que tienen registros válidos.
5. Utilizar **dictionary comprehension** para generar un diccionario con el identificador de cada servidor y su consumo de memoria convertido.
Se consideran válidos los registros cuyo consumo de memoria esté comprendido entre **0 y 32768 MB**, ambos incluidos. Este rango es una regla de validación simplificada para el ejercicio.

## Código 

```python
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
```

## Salida esperada

```plain text
Memoria en GB: [8.0, 16.0, 4.0, 12.0]
Data Centers: ['Barcelona', 'Madrid', 'Valencia']
Memoria por servidor: {'SRV01': 8.0, 'SRV02': 16.0, 'SRV04': 4.0, 'SRV06': 12.0}
```

## Relación con Ingeniería de Datos

![Imagen](images/clase-21-programacion-funcional/image-003.png)

---

# Ejemplo resuelto 2. Análisis de ventas mediante funciones dinámicas

## Enunciado

> 📖 Una empresa de comercio electrónico dispone de un conjunto de ventas realizadas en distintas categorías de productos.
El departamento de Ingeniería de Datos necesita implementar un sistema que permita aplicar diferentes porcentajes de impuestos o descuentos sobre los importes.

El programa debe:

1. Crear una función que **devuelva otra función** para aplicar un porcentaje de incremento o descuento.
2. Generar dinámicamente dos funciones: una para aplicar un **IVA del 21 %** y otra para aplicar un **descuento del 10 %**.
3. Utilizar **list comprehension** para calcular los importes con IVA de las ventas superiores a 100 €.
4. Utilizar **set comprehension** para identificar las categorías con ventas superiores a 100 €.
5. Utilizar **dictionary comprehension** para obtener los importes con descuento de esas ventas.
En este ejemplo, IVA y descuento se aplican **por separado** al importe original.

## Código resuelto

```python
# Datos originales
ventas = [
    {"id": 101, "categoria": "Hardware", "importe": 250},
    {"id": 102, "categoria": "Software", "importe": 80},
    {"id": 103, "categoria": "Hardware", "importe": 400},
    {"id": 104, "categoria": "Servicios", "importe": 150},
    {"id": 105, "categoria": "Software", "importe": 60},
    {"id": 106, "categoria": "Servicios", "importe": 300}
]


# 1. Función que devuelve otra función
def crear_ajustador(porcentaje):

    def ajustar(importe):
        return round(importe * (1 + porcentaje / 100), 2)

    return ajustar


# 2. Crear funciones dinámicamente
aplicar_iva = crear_ajustador(21)
aplicar_descuento = crear_ajustador(-10)


# 3. List comprehension: ventas con IVA
ventas_con_iva = [
    aplicar_iva(v["importe"])
    for v in ventas
    if v["importe"] > 100
]


# 4. Set comprehension: categorías únicas
categorias = {
    v["categoria"]
    for v in ventas
    if v["importe"] > 100
}


# 5. Dictionary comprehension: ventas con descuento
ventas_con_descuento = {
    v["id"]: aplicar_descuento(v["importe"])
    for v in ventas
    if v["importe"] > 100
}


# Resultados
print("Ventas con IVA:", ventas_con_iva)
print("Categorías:", sorted(categorias))
print("Ventas con descuento:", ventas_con_descuento)
```

## Salida esperada

```plain text
Ventas con IVA: [302.5, 484.0, 181.5, 363.0]
Categorías: ['Hardware', 'Servicios']
Ventas con descuento: {101: 225.0, 103: 360.0, 104: 135.0, 106: 270.0}
```

# Ejemplo resuelto 3. Análisis de ejecuciones de pipelines de datos

## Enunciado

> 📖 Una empresa utiliza varios **pipelines de Ingeniería de Datos** para procesar información de ventas, inventario y clientes. Cada ejecución de un pipeline registra su identificador, el nombre del pipeline, la duración en minutos, el número de registros procesados y su estado (`OK` o `ERROR`).
Se necesita desarrollar un programa en Python que combine **programación orientada a objetos**, **comprehensions** y **programación funcional** para analizar estas ejecuciones.

El programa debe:

1. Definir la clase `EjecucionPipeline`, que represente una ejecución y permita calcular cuántos registros procesa por minuto.
2. Crear varios **objetos** a partir de los datos proporcionados.
3. Definir una función `aplicar(funcion, objeto)` que reciba una función como argumento y la ejecute sobre un objeto.
4. Utilizar una **list comprehension** para obtener la velocidad de procesamiento de las ejecuciones correctas.
5. Utilizar una **set comprehension** para identificar los nombres de los pipelines que terminaron correctamente.
6. Utilizar una **dictionary comprehension** para asociar cada identificador de ejecución correcta con su número de registros procesados.
7. Crear una función que **devuelva otra función** para comprobar si una ejecución alcanza una velocidad mínima y utilizarla dentro de una comprehension.
> **Reglas:** una ejecución es correcta cuando su estado es `OK`. Todos los datos tienen una duración positiva para que pueda calcularse la velocidad de procesamiento. En este ejercicio, los identificadores de ejecución son únicos.

---

## Datos de entrada

| ID | Pipeline | Duración (min) | Registros | Estado |
| --- | --- | --- | --- | --- |
| E01 | Ventas | 5 | 10000 | OK |
| E02 | Inventario | 4 | 6000 | OK |
| E03 | Clientes | 6 | 9000 | ERROR |
| E04 | Ventas | 8 | 12000 | OK |
| E05 | Clientes | 3 | 7500 | OK |
| E06 | Inventario | 2 | 2000 | ERROR |

---

## Código 

```python
# 1. Clase que representa una ejecución de un pipeline
class EjecucionPipeline:
    def __init__(self, id_ejecucion, pipeline, duracion, registros, estado):
        self.id_ejecucion = id_ejecucion
        self.pipeline = pipeline
        self.duracion = duracion
        self.registros = registros
        self.estado = estado

    def velocidad(self):
        """Devuelve los registros procesados por minuto."""
        return self.registros / self.duracion


# 2. Creación de objetos
ejecuciones = [
    EjecucionPipeline("E01", "Ventas", 5, 10000, "OK"),
    EjecucionPipeline("E02", "Inventario", 4, 6000, "OK"),
    EjecucionPipeline("E03", "Clientes", 6, 9000, "ERROR"),
    EjecucionPipeline("E04", "Ventas", 8, 12000, "OK"),
    EjecucionPipeline("E05", "Clientes", 3, 7500, "OK"),
    EjecucionPipeline("E06", "Inventario", 2, 2000, "ERROR")
]


# 3. Función de orden superior: recibe otra función
def aplicar(funcion, objeto):
    return funcion(objeto)


# 4. List comprehension + función como argumento
# Resultado: velocidades de ejecuciones correctas
velocidades = [
    aplicar(lambda ejecucion: ejecucion.velocidad(), e)
    for e in ejecuciones
    if e.estado == "OK"
]


# 5. Set comprehension: nombres sin duplicados
pipelines_correctos = {
    e.pipeline
    for e in ejecuciones
    if e.estado == "OK"
}


# 6. Dictionary comprehension: ID -> registros procesados
registros_por_ejecucion = {
    e.id_ejecucion: e.registros
    for e in ejecuciones
    if e.estado == "OK"
}


# 7. Función que devuelve otra función (closure)
def crear_filtro_velocidad(minima):
    def cumple(ejecucion):
        return ejecucion.velocidad() >= minima
    return cumple


# Crear una función para identificar ejecuciones rápidas
es_rapida = crear_filtro_velocidad(1800)

# List comprehension + función devuelta por otra función
ids_rapidos = [
    e.id_ejecucion
    for e in ejecuciones
    if e.estado == "OK" and es_rapida(e)
]


# Resultados
print("Velocidades (registros/min):", velocidades)
print("Pipelines correctos:", sorted(pipelines_correctos))
print("Registros por ejecución:", registros_por_ejecucion)
print("Ejecuciones rápidas (>= 1800 registros/min):", ids_rapidos)
```

---

## Salida esperada

```plain text
Velocidades (registros/min): [2000.0, 1500.0, 1500.0, 2500.0]
Pipelines correctos: ['Clientes', 'Inventario', 'Ventas']
Registros por ejecución: {'E01': 10000, 'E02': 6000, 'E04': 12000, 'E05': 7500}
Ejecuciones rápidas (>= 1800 registros/min): ['E01', 'E05']
```

# Ejercicio Propuesto P1: **Sistema de análisis de envíos logísticos**

## Enunciado

> 📖 Una empresa de logística recibe diariamente pedidos de envío. Cada pedido tiene un identificador, un destino y un peso, pero **el coste de transporte depende del tipo de envío**.
El equipo de Ingeniería de Datos quiere analizar estos pedidos sin modificar los registros originales. Para ello, debes construir un programa que combine:

- **Programación orientada a objetos:** para representar los envíos.
- **Herencia y polimorfismo:** para calcular sus costes según el tipo.
- **Comprehensions:** para filtrar y transformar colecciones de objetos.
- **Programación funcional:** para pasar funciones como argumentos y crear funciones que devuelvan otras funciones.
El resultado será un pequeño informe con los envíos caros, los tipos de envío disponibles y los importes finales tras aplicar un descuento.

## Reglas del negocio

Todos los envíos incluyen los siguientes datos:

| Atributo | Descripción |
| --- | --- |
| `envio_id` | Identificador único, por ejemplo `E01` |
| `destino` | Ciudad de destino |
| `peso` | Peso del paquete en kilogramos |

Hay tres modalidades, con las siguientes tarifas:

| Tipo de envío | Regla para calcular el coste (€) |
| --- | --- |
| Nacional | `peso * 2 + 3` |
| Internacional | `peso * 2 + 15` |
| Urgente | `(peso * 2) * 1.5` |

> **Importante:** Las tarifas son ficticias y se utilizan únicamente con fines educativos. Los importes se expresan en euros.

## Parte A. Crear la jerarquía de clases

### A.1. Superclase `Envio`

Implementa una clase `Envio` que:

1. Reciba `envio_id`, `destino` y `peso` en su constructor.
2. Almacene esos datos como atributos de instancia.
3. Implemente `calcular_coste()` con la tarifa base `peso * 2`.
4. Implemente `mostrar_informacion()`, que devuelva un **string** con el identificador, el destino y el peso.
### A.2. Subclases

Crea tres clases hijas de `Envio`:

- `EnvioNacional`
- `EnvioInternacional`
- `EnvioUrgente`
Cada subclase debe sobrescribir `calcular_coste()` para aplicar su tarifa. **Usa ****`super().calcular_coste()`** para obtener el coste base, sin repetir el cálculo `peso * 2`.

No es necesario añadir atributos nuevos a estas subclases ni redefinir sus constructores.

![Imagen](images/clase-21-programacion-funcional/image-004.png)

## Parte B. Crear objetos y aplicar polimorfismo

Una vez implementadas las clases, crea **exactamente estos siete objetos**, en el orden indicado:

```python
# Ejecuta este bloque después de definir las cuatro clases.
envios = [
    EnvioNacional("E01", "Madrid", 2),
    EnvioInternacional("E02", "París", 3),
    EnvioUrgente("E03", "Sevilla", 4),
    EnvioNacional("E04", "Valencia", 5),
    EnvioInternacional("E05", "Roma", 1),
    EnvioUrgente("E06", "Bilbao", 2),
    EnvioNacional("E07", "Málaga", 1),
]
```

Recorre la colección y muestra para cada objeto su identificador y su coste. Debes utilizar **la misma llamada ****`envio.calcular_coste()`** independientemente de la clase concreta del objeto.

**Pregunta para responder en un comentario de código:** ¿Por qué esta llamada ejecuta una versión diferente de `calcular_coste()` dependiendo del objeto?

## Parte C. Aplicar comprehensions

Resuelve los tres apartados **sin utilizar ****`for`**** convencionales para construir las colecciones**. Puedes usar `for` dentro de las comprehensions.

### C.1. List comprehension: envíos de coste elevado

Crea una lista `envios_caros` con los **identificadores** de los envíos cuyo coste sea **mayor o igual a 12 €**.

Usa `calcular_coste()` dentro de la condición.

### C.2. Set comprehension: modalidades utilizadas

Crea un conjunto `tipos_envio` con los nombres de las clases de los objetos que aparecen en `envios`.

Pista: puedes obtener el nombre de la clase de un objeto con `type(objeto).__name__`.

### C.3. Dictionary comprehension: costes por envío

Crea un diccionario `costes_por_envio` que relacione cada `envio_id` con su coste calculado. Incluye **todos** los envíos.

## Parte D. Aplicar programación funcional

### D.1. Funciones como argumentos

Implementa la siguiente función genérica:

```python
def aplicar_operacion(funcion, valor):
    # Completar
    pass
```

Debe recibir una función y un valor, ejecutar la función recibida sobre ese valor y devolver el resultado.

Después, crea una función `redondear_euros(importe)` que devuelva el importe redondeado a dos decimales.

Comprueba que puedes llamar a `aplicar_operacion(redondear_euros, 12.345)` y obtener `12.35`.

### D.2. Función que devuelve otra función

Implementa `crear_descuento(porcentaje)`. Esta función debe **devolver otra función** que reciba un importe y aplique el descuento indicado.

Ejemplo del comportamiento requerido:

```python
descontar_10 = crear_descuento(10)
print(descontar_10(100))  # 90.0
```

La función interna debe conservar el porcentaje recibido por la función externa.

### D.3. Combinación de programación funcional y dictionary comprehension

Construye `costes_con_descuento`, un nuevo diccionario que:

5. Incluya **solo** los envíos cuyo coste original sea mayor o igual a 12 €.
6. Use el identificador del envío como clave.
7. Use como valor el coste tras aplicar un **10 % de descuento**.
8. Calcule ese valor combinando `aplicar_operacion()`, la función creada con `crear_descuento(10)` y `redondear_euros()`.
9. No modifique ningún objeto ni el diccionario `costes_por_envio`.
> Puedes realizar las dos operaciones sobre el valor con llamadas anidadas a `aplicar_operacion()`.

## Parte E. Mostrar el informe final

El programa debe imprimir los siguientes apartados, en este orden:

10. Coste calculado de cada envío.
11. Identificadores de `envios_caros`.
12. Modalidades de `tipos_envio`.
13. Diccionario `costes_por_envio`.
14. Diccionario `costes_con_descuento`.
Para presentar `tipos_envio` de forma ordenada, utiliza `sorted(tipos_envio)`; el conjunto original no tiene un orden garantizado.

### Resultados esperados

Puedes utilizar estos resultados para comprobar tu implementación. **No son una solución del código**.

```plain text
E01: 7.0 €
E02: 21.0 €
E03: 12.0 €
E04: 13.0 €
E05: 17.0 €
E06: 6.0 €
E07: 5.0 €

Envíos caros: ['E02', 'E03', 'E04', 'E05']

Tipos de envío: ['EnvioInternacional', 'EnvioNacional', 'EnvioUrgente']

Costes por envío: {'E01': 7.0, 'E02': 21.0, 'E03': 12.0, 'E04': 13.0, 'E05': 17.0, 'E06': 6.0, 'E07': 5.0}

Costes con descuento: {'E02': 18.9, 'E03': 10.8, 'E04': 11.7, 'E05': 15.3}
```

## 8. Restricciones

- Deben existir **cuatro clases**: una superclase y tres subclases.
- Las tres subclases deben usar **herencia, sobrescritura de métodos y ****`super()`**.
- El cálculo del coste debe realizarse mediante **polimorfismo**; evita cadenas de `if/elif` que comprueben el tipo de envío.
- Debes emplear al menos **una list comprehension, una set comprehension y dos dictionary comprehensions**.
- Debes incluir **una función que reciba otra función** y **una función que devuelva otra función**.
- No utilices `map()`, `filter()`, `reduce()`, Pandas ni bibliotecas externas: trabaja con los conceptos estudiados.
- Los objetos y los datos originales no deben modificarse durante la generación del informe.
---

# Sesión 2: lambda, map(), fillter(), y reduce()

## Ejemplos de construcción de funciones en tiempo de ejecución: Funciones Lambda

![Imagen](images/clase-21-programacion-funcional/image-005.png)
![Imagen](images/clase-21-programacion-funcional/image-006.png)
![Imagen](images/clase-21-programacion-funcional/image-007.png)
---

![Imagen](images/clase-21-programacion-funcional/image-008.png)
![Imagen](images/clase-21-programacion-funcional/image-009.png)
![Imagen](images/clase-21-programacion-funcional/image-010.png)
---

>
- Las funciones normales tienen nombre. Se definen con la palabra clave `def`.
- Las funciones `lambda` se utilizan normalmente para funciones cortas que es conveniente definir en el punto en el que se llaman.
- Las funciones `lambda` también se denominan funciones anónimas o funciones en línea.
- Una función `lambda` puede recibir cualquier número de argumentos, pero sólo puede devolver un valor.

---

### Otros ejemplos de funciones lambda

Función que calcula el cubo de un número:

```python
def cubo(a):
    return a**3

b = cubo
print(b(8))
```
```python
cubo = lambda a: a**3

b = cubo
print(b(8))
```
Salida:
Salida:
```plain text
512
```
```plain text
512
```
---

## Otros ejemplos de funciones lambda

Función que recibe 3 argumentos y devuelve el promedio de ellos:
Con lambda:
```python
def promedio(x, y, z):
    return (x + y + z) / 3

print(promedio(2, 4, 11))
```
```python
promedio = lambda x, y, z: (x + y + z) / 3

print(promedio(2, 4, 11))
```
Salida:
Salida:
```plain text
5.666666666666667
```
```plain text
5.666666666666667
```
---

## Mas ejemplos de funciones lambda

Función que recibe nombre y apellido para imprimirlo

```python
def nomb_comp(Nombre, Apellido):
    return f'El nombre completo es: {Nombre} {Apellido}'

x = nomb_comp
print(x('Nicolás', 'Pérez'))
```

Salida:

```plain text
El nombre completo es: Nicolás Pérez
```

---

Con lambda:

```python
nomb_comp = lambda Nombre, Apellido: f'El nombre completo es: {Nombre} {Apellido}'

t = nomb_comp('Nicolás', 'Pérez')
print(t)
```

Salida:

```plain text
El nombre completo es: Nicolás Pérez
```

---

También pueden ser pasadas directamente al `print()`

```python
def promedio(x, y, z):
    return (x + y + z) / 3

print(promedio(2, 4, 11))
```

Salida:

```plain text
5.666666666666667
```

---

Con lambda + print()

```python
print((lambda x, y, z: (x + y + z) / 3)(2, 4, 11))
```

Salida:

```plain text
5.666666666666667
```

---

Mas ejemplos:

```python
def cubo(a):
    return a**3

b = cubo
print(b(8))
```

salida:

```plain text
512
```

---

Se puede hacer así:

```python
print((lambda a: a**3)(8))
```

Salida:

```plain text
512
```

---

Lambda también puede asignarse a una variable y luego invocarse:

```python
p = lambda a: a**3
print(p(8))

```

Salida:

```plain text
512
```

---

```python
q = lambda x, y, z: (x + y + z) / 3
print(q(2, 4, 11))

```

Salida:

```plain text
5.666666666666667
```

---

Los datos tipos contenedores (listas, tuplas, entre otros) también pueden pasarse a una función `lambda`. Por ejemplo, una función `lambda` que calcula la media de los números de una lista puede pasarse a la función `print()`:

```python
lista_1 = [1, 2, 3, 4, 5]
print((lambda L1: sum(L1)/len(L1))(lista_1))
```

salida:

```plain text
3.0
```

---

```python
tupla_2 = (1, 2, 3, 4, 5)
print((lambda t2: sum(t2)/len(t2))(tupla_2))

```

salida:

```plain text
3.0
```

---

## Funciones de orden superior.

Una función de orden superior es una función que puede recibir otras funciones como argumentos o devolverlos:

```python
def incrementar(x):
    return x + 1

def func_orden_sup(x, func):
    return x + func(x)

resultado = func_orden_sup(2, incrementar)
# 2 + (2 + 1)
print(resultado)
```

salida:

```plain text
5
```

---

```python
incrementar = lambda x: x + 1

func_orden_sup = lambda x, func: x + func(x)

resultado = func_orden_sup(2, incrementar)
print(resultado)
```

salida:

```plain text
5
```

---


Otro ejemplo, podemos pasar una función lambda a la función `built-in` llamada `sorted()` para ordenar un diccionario por valores:


```python
d = {'Aceite': 230, 'Pan': 150, 'Salmón': 175, 'Jamón': 35}
d1 = sorted(d.items(), key = lambda a: a[1])
print(d1)
```

salida:

```plain text
[('Jamón', 35), ('Pan', 150), ('Salmón', 175), ('Aceite', 230)
```

---

> Para facilitar la programación funcional, Python proporciona 3 funciones de orden superior: `map()`, `filter()` y `reduce()`.

---

### `map()`: su objetivo principal es hacer transformaciones a una lista dada de elementos.

🧾 **Sintaxis general de ****`map()`**

```python
map(funcion, iterable)
```

### ✅ **Parámetros:**

- `funcion`: Una función que se aplicará a cada elemento del iterable. Puede ser:
- una función definida con `def`
- una función anónima `lambda`
- `iterable`: Una secuencia como una lista, tupla, conjunto, etc.
> Nota: Si usas map() en Python 3, devuelve un objeto iterable tipo map, por lo que normalmente se convierte a lista con list().

![Imagen](images/clase-21-programacion-funcional/image-011.png)
![Imagen](images/clase-21-programacion-funcional/image-012.png)
![Imagen](images/clase-21-programacion-funcional/image-013.png)
---

```python
numeros = [1, 2, 3, 4]
numeros_2 = []
for i in numeros:
    numeros_2.append(i * 2)
print(numeros)
print(numeros_2)
```

salida:

```plain text
[1, 2, 3, 4]
[2, 4, 6, 8]
```

Esto se puede hacer prácticamente en una sola línea usando `map()` y `lambda`:

```python
numeros = [1, 2, 3, 4]
numeros_3 = list(map(lambda i: i*2, numeros))
print(numeros_3)
```

salida:

```plain text
[2, 4, 6, 8]
```

---

### Con set()

```python
numeros = [1, 2, 3, 4]
numeros_3 = set(map(lambda i: i*2, numeros))
print(numeros_3)

```

salida:

```plain text
{8, 2, 4, 6}
```

---

```python
numeros_3 = tuple(map(lambda i: i*2, numeros))
print(numeros_3)
```

salida:

```plain text
(2, 4, 6, 8)
```

---


Mas ejemplos con `map()`

```python
numeros_4 = [1, 2, 3, 4]
numeros_5 = [5, 6, 7]
print(numeros_4)
print(numeros_5)
print()
resultado = list(map(lambda x, y: x + y, numeros_4, numeros_5))
print(resultado)
```

salida:

```plain text
[1, 2, 3, 4]
[5, 6, 7]

[6, 8, 10]
```

---

Uso de `map()` con diccionarios, compara con el codigo sin usar lambda y map


```python
# Items ordenes de compra almacenada en una lista de diccionarios
items = [
    {
        'producto': 'camisa',
        'precio': 100,
    },
    {
        'producto': 'pantalones',
        'precio': 300
    },
    {
        'producto': 'pantalones 2',
        'precio': 200
    }
]

# Quiero transformar esa información a una lista que
# solo contenga los precios: precios = [100, 200, 300]

precios = list(map(lambda item: item['precio'], items))
print(precios)
```

salida:

```plain text
[100, 300, 200]
```

---

```python
# Items ordenes de compra almacenadas en una lista de diccionarios
items = [
    {
        'producto': 'camisa',
        'precio': 100,
    },
    {
        'producto': 'pantalones',
        'precio': 300,
    },
    {
        'producto': 'pantalones 2',
        'precio': 200
    }
]

# Función que recibe la lista de items y extrae los precios
def obtener_precios(lista_items):
    precios = []
    for item in lista_items:
        precios.append(item['precio'])
    return precios

# Usamos la función
precios = obtener_precios(items)
print(precios)
```

---

Supongamos que a la lista original le falta añadir un atributo, digamos: impuestos. En este caso no se puede hacer solo con lambda ya que la operación de añadir esa clave impuestos a la lista no se hace en una sola línea:

```python
def añadir_impuestos(item):
    item['impuestos'] = item['precio'] * .15
    return item

new_items = list(map(añadir_impuestos, items))
print(new_items)
```

Salida:

```plain text
[{'producto': 'camisa', 'precio': 100, 'impuestos': 15.0}, {'producto': 'pantalones', 'precio': 300, 'impuestos': 45.0}, {'producto': 'pantalones 2', 'precio': 200, 'impuestos': 30.0}]
```

---

### `filter()`. Filtrar elementos de una lista. Se seleccionan ciertos elementos para que pertenezcan a una nueva lista.


🧾 **Sintaxis de ****`filter()`**

```python
filter(funcion, iterable)
```

### ✅ **Parámetros:**

- `funcion`: Una función que devuelve `True` o `False` para cada elemento. Solo los elementos que hagan que esta función devuelva `True` serán incluidos en el resultado.
- Puede ser una función definida con `def` o una `lambda`.
- `iterable`: Una secuencia como una lista, tupla, etc.
> 🔁 Al igual que map(), filter() devuelve un objeto iterable tipo filter, por lo tanto, se suele convertir en list() para ver el resultado.

![Imagen](images/clase-21-programacion-funcional/image-014.png)
![Imagen](images/clase-21-programacion-funcional/image-015.png)
![Imagen](images/clase-21-programacion-funcional/image-016.png)
---

```python
numbers = [1,2,3,4,5]
print(numbers)
new_numbers = list(filter(lambda x: x % 2 == 0, numbers))
print(new_numbers)
```

salida:

```plain text
[1, 2, 3, 4, 5]
[2, 4]
```

---

```python
numbers = [1, 2, 3, 4, 5]
print(numbers)

def es_par(x):
    return x % 2 == 0

new_numbers = []
for numero in numbers:
    if es_par(numero):
        new_numbers.append(numero)

print(new_numbers)
```

---

Otro ejemplo:

Dada la siguiente lista de diccionarios:

```python
matches = [
    {
        'home_team': 'España',
        'away_team': 'Italia',
        'home_team_score': 3,
        'away_team_score': 1,
        'home_team_result': 'Win'
    },
    {
        'home_team': 'Francia',
        'away_team': 'Alemania',
        'home_team_score': 1,
        'away_team_score': 1,
        'home_team_result': 'Draw'
    },
    {
        'home_team': 'Portugal',
        'away_team': 'Suiza',
        'home_team_score': 5,
        'away_team_score': 0,
        'home_team_result': 'Win'
    },
]
# Necesitamos filtrar solo los equipos locales que ganaron
```

---

### Necesitamos filtrar solo los equipos locales que ganaron

---

Veamos el estado original

```python
# Veamos el estado original
print(matches)
```

salida:

```plain text
[{'home_team': 'España', 'away_team': 'Italia', 'home_team_score': 3, 'away_team_score': 1, 'home_team_result': 'Win'}, {'home_team': 'Francia', 'away_team': 'Alemania', 'home_team_score': 1, 'away_team_score': 1, 'home_team_result': 'Draw'}, {'home_team': 'Portugal', 'away_team': 'Suiza', 'home_team_score': 5, 'away_team_score': 0, 'home_team_result': 'Win'}]
```

---

Veamos el nro de partidos
```python
print(len(matches))


```

salida:

```plain text
3
```

---

```python
new_list = list(filter(lambda item: item['home_team_result'] == 'Win', matches))
print(new_list)
print(len(new_list))
```

salida:

```plain text
[{'home_team': 'España', 'away_team': 'Italia', 'home_team_score': 3, 'away_team_score': 1, 'home_team_result': 'Win'}, {'home_team': 'Portugal', 'away_team': 'Suiza', 'home_team_score': 5, 'away_team_score': 0, 'home_team_result': 'Win'}]
2
```

---

```python
lst1 = ['A', 'X', 'Y', '3', 'M', '4', 'D']
f1 = filter(str.isalpha, lst1)
print(list(f1))
```

salida:

```plain text
['A', 'X', 'Y', 'M', 'D']
```

---

Código con filter y def (sin lambda)

```python
def fun(n):
    if n % 5 == 0:
        return True
    else:
        return False

lst2 = [5, 10, 18, 27, 25]
f2 = filter(fun, lst2)
print(list(f2))
```

salida:

```plain text
[5, 10, 25]
```

---

Código con lambda + filter

```python
lst2 = [5, 10, 18, 27, 25]

# Usamos lambda en lugar de la función 'fun'
f2 = filter(lambda n: n % 5 == 0, lst2)

print(list(f2))
```

salida:

```plain text
[5, 10, 25]
```

---

### `reduce()`. "Reducir a un único valor".

🧾 **Sintaxis general de ****`reduce()`**

```python
from functools import reduce

reduce(funcion, iterable[, valor_inicial])
```

### ✅ **Parámetros:**

15. **`funcion`**:
Una función que toma dos argumentos y devuelve un valor. Esta función se aplica acumulativamente a los elementos del iterable.
16. **`iterable`**:
Una secuencia como lista, tupla, etc.
17. **`valor_inicial`** (opcional):
Valor inicial que se usa como primer argumento en la primera llamada.
---

![Imagen](images/clase-21-programacion-funcional/image-017.png)
![Imagen](images/clase-21-programacion-funcional/image-018.png)
![Imagen](images/clase-21-programacion-funcional/image-019.png)
---

![Imagen](images/clase-21-programacion-funcional/image-020.png)
![Imagen](images/clase-21-programacion-funcional/image-021.png)
![Imagen](images/clase-21-programacion-funcional/image-022.png)
---

**Ejemplo**: Se tiene una lista de números enteros  `numbers = [1, 2, 3, 4]`
Utiliza la función `reduce()` del módulo `functools` junto con una función `lambda` para calcular la **suma acumulada** de todos los elementos de la lista. La función `lambda` debe recibir dos parámetros: un **acumulador (****`counter`****)** y un **elemento actual (****`item`****)**, y devolver la suma de ambos.

```python
import functools

numbers = [1, 2, 3, 4]
result = functools.reduce(lambda counter, item: counter + item, numbers)
print(result)
```

salida:

```plain text
10
```

| Iteration | Counter | Item | Return |
| --- | --- | --- | --- |
| 1 | 0 | 1 | 1 |
| 2 | 1 | 2 | 3 |
| 3 | 3 | 3 | 6 |
| 4 | 6 | 4 | 10 |

---

Versión sin funciones de orden superior
```python
numbers = [1, 2, 3, 4]

def sumar_lista(lista):
    total = 0
    for numero in lista:
        total += numero
    return total

result = sumar_lista(numbers)
print(result)

```

salida:

```plain text
10
```

| Iteration | Counter | Item | Return |
| --- | --- | --- | --- |
| 1 | 0 | 1 | 1 |
| 2 | 1 | 2 | 3 |
| 3 | 3 | 3 | 6 |
| 4 | 6 | 4 | 10 |

---

Veamos otro ejemplo de `reduce()` con un diccionario para calcular el precio total:

```python
import functools
items = [
    {
        'producto': 'camisa',
        'precio': 100,
    },
    {
        'producto': 'pantalones',
        'precio': 300
    },
    {
        'producto': 'pantalones 2',
        'precio': 200
    }
]

def accum(counter, item):
    print('counter => ',counter)
    print('item => ',item)
    return counter + item['precio']

total = functools.reduce(accum, items, 0)
print(total)
```

salida:

```plain text
counter => 0
item => {'producto': 'camisa', 'precio': 100}
counter => 100
item => {'producto': 'pantalones', 'precio': 300}
counter => 400
item => {'producto': 'pantalones 2', 'precio': 200}
600
```

---

# Ejercicio propuesto P2. Procesamiento de pedidos de una tienda online

### Enunciado

> 📖 Una tienda online almacena los pedidos recibidos durante una jornada en una lista de diccionarios. El departamento de análisis necesita seleccionar los pedidos completados, calcular su importe con impuestos y obtener el total de facturación correspondiente.
Desarrolla un programa en Python utilizando **funciones ****`lambda`**** y las funciones de orden superior ****`filter()`****, ****`map()`**** y ****`reduce()`**.

### Datos iniciales

```python
pedidos = [
    {"pedido_id": "P001", "cliente": "Ana", "importe": 120.0, "estado": "completado"},
    {"pedido_id": "P002", "cliente": "Luis", "importe": 80.0, "estado": "pendiente"},
    {"pedido_id": "P003", "cliente": "Marta", "importe": 250.0, "estado": "completado"},
    {"pedido_id": "P004", "cliente": "Pedro", "importe": 60.0, "estado": "cancelado"},
    {"pedido_id": "P005", "cliente": "Lucía", "importe": 150.0, "estado": "completado"},
]
```

### Actividades

18. **Filtrado con ****`filter()`**. Obtén una nueva lista que contenga únicamente los pedidos cuyo `estado` sea `"completado"`. Utiliza una función `lambda` como criterio de selección.
19. **Transformación con ****`map()`**. A partir de los pedidos completados, genera una nueva lista de diccionarios con los campos `pedido_id`, `cliente` e `importe_final`. El `importe_final` será el importe original más un **21 % de IVA**. Redondea el resultado a dos decimales. No modifiques los diccionarios originales.
20. **Acumulación con ****`reduce()`**. Calcula la suma de todos los `importe_final` de los pedidos completados. Usa un acumulador inicial de `0`.
21. **Función ****`lambda`**** independiente**. Define una función `lambda` que reciba un importe y devuelva `"Alto"` si es mayor o igual a 200 €, y `"Normal"` en caso contrario. Aplícala a los importes finales mediante `map()` para generar una lista de clasificaciones.
22. **Presentación**. Muestra los pedidos completados, los pedidos transformados, las clasificaciones y la facturación total.
### Requisitos

- Utiliza `lambda` al menos en las operaciones de filtrado, transformación y clasificación.
- Utiliza obligatoriamente `filter()`, `map()` y `reduce()`.
- Importa `reduce` desde `functools`.
- Convierte a lista los resultados de `filter()` y `map()` cuando necesites mostrarlos o reutilizarlos.
- Mantén sin cambios la lista original `pedidos`.
### Comprobaciones

Al ejecutar el programa, verifica que:

- Se seleccionan **3 pedidos completados**.
- Los importes finales son **145.20 €, 302.50 € y 181.50 €**, en el mismo orden que los pedidos originales.
- La facturación total con IVA es **629.20 €**.
- Las clasificaciones son **`["Normal", "Alto", "Normal"]`**.
---

## Ejercicio propuesto P3. Análisis de ejecuciones de pipelines de datos

> 📖
### Enunciado

Un equipo de ingeniería de datos registra la duración, el volumen procesado y el resultado de las ejecuciones de varios pipelines ETL. El objetivo es elaborar un pequeño informe con las ejecuciones correctas, los datos procesados y el consumo de tiempo de ejecución.

Desarrolla el procesamiento utilizando **`lambda`****, ****`filter()`****, ****`map()`****, ****`reduce()`**** y ****`sorted()`**, evitando modificar los registros originales.

### Datos iniciales

```python
ejecuciones = [
    {"pipeline": "ventas", "duracion_min": 18, "registros": 12000, "estado": "ok"},
    {"pipeline": "clientes", "duracion_min": 32, "registros": 8000, "estado": "ok"},
    {"pipeline": "inventario", "duracion_min": 12, "registros": 0, "estado": "error"},
    {"pipeline": "facturas", "duracion_min": 45, "registros": 15000, "estado": "ok"},
    {"pipeline": "devoluciones", "duracion_min": 26, "registros": 4000, "estado": "ok"},
    {"pipeline": "proveedores", "duracion_min": 15, "registros": 0, "estado": "error"},
]
```

### Actividades

23. **Filtrado de ejecuciones exitosas**. Usa `filter()` y una función `lambda` para obtener únicamente los registros cuyo `estado` sea `"ok"`.
24. **Detección de ejecuciones lentas**. A partir de las ejecuciones exitosas, crea otra lista con aquellas cuya duración sea **superior a 25 minutos**.
25. **Transformación de datos**. Utiliza `map()` y `lambda` para crear una nueva lista de diccionarios con estos campos:
- `pipeline`: nombre del pipeline.
- `duracion_min`: duración original.
- `duracion_seg`: duración convertida a segundos.
- `registros`: número de registros procesados.
26. **Total de registros procesados**. Utiliza `reduce()` con valor inicial `0` para sumar los registros de todas las ejecuciones exitosas.
27. **Tiempo total de procesamiento**. Utiliza otra llamada a `reduce()` para sumar la duración, en minutos, de las ejecuciones exitosas.
28. **Ordenación**. Ordena los pipelines exitosos de **mayor a menor duración** mediante `sorted()` y una función `lambda` aplicada al parámetro `key`.
29. **Informe final**. Muestra el número de ejecuciones exitosas, los pipelines lentos, la lista transformada, el total de registros, el tiempo acumulado y los nombres de los pipelines ordenados por duración.
### Requisitos

- Utiliza **al menos dos llamadas a ****`filter()`**, una a `map()`, dos a `reduce()` y una a `sorted()`.
- Emplea funciones `lambda` en las operaciones anteriores.
- Usa `list()` para materializar los resultados que corresponda.
- No utilices bibliotecas externas como `pandas` o `numpy`.
- No modifiques la lista original `ejecuciones`.
### Comprobaciones

Al ejecutar el programa, verifica que:

- Existen **4 ejecuciones exitosas**.
- Los pipelines lentos son **`clientes`****, ****`facturas`**** y ****`devoluciones`**.
- Se procesaron **39 000 registros** en las ejecuciones exitosas.
- El tiempo total de estas ejecuciones es **121 minutos**.
- El orden de mayor a menor duración es: **`facturas`****, ****`clientes`****, ****`devoluciones`****, ****`ventas`**.
---

