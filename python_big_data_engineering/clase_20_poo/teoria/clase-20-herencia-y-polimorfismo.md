# 📋Clase 20 Herencia y Polimorfismo

# Sesión 1: Herencia

## 📌 Definición de Herencia

> Es un mecanismo que permite crear nuevas clases como una extensión de otras clases ya definidas. La clase que se extiende (hija) hereda los métodos y atributos de la clase extendida (Padre), pudiendo sobrescribirlos y cambiar así su comportamiento.

> Para indicar que una clase hereda de otra se usa el mismo nombre de la clase de la que se hereda entre paréntesis después del nombre de la nueva clase.

---

```python
class Mamifero:
    def __init__(self, sangre):
        self.sangre = sangre
    def tipo_sangre(self):
        print(self.sangre)

class Elefante(Mamifero):
    def tipo_sangre(self):
        print('El tipo de sangre es', self.sangre)
j = Elefante('Frío')
j.tipo_sangre()
```

**Salida esperada:**

```plain text
El tipo de sangre es Frío
```

---

# 📌 Sobrescribir métodos y añadir atributos

> Si se quiere especificar un nuevo atributo cuando se crea un objeto Elefante bastaría con escribir un nuevo método `__init__` para la clase que se ejecutaría en lugar del `__init__` heredado.

---

```python
class Mamifero:
    def __init__(self, sangre):
        self.sangre = sangre
    def tipo_sangre(self):
        print(self.sangre)
class Elefante(Mamifero):
    def __init__(self, sangre, sexo):
        self.sangre = sangre
        self.sexo = sexo
    def tipo_sangre(self):
        print('El tipo de sangre es', self.sangre)
j = Elefante('Frío', 'hembra')
j.sexo  # 'hembra'
```
**Salida esperada:**

```plain text
'hembra'
```
---

# 📌 Ejemplo sin herencia

> La herencia es la capacidad que tiene una clase de heredar los atributos y métodos de otra, algo que nos permite reutilizar código y hacer programas óptimos.

> **Ejemplo sin herencia:** Supongamos que nos piden diseñar una estructura para una tienda que vendía tres tipos de productos: adornos, alimentos y libros. Si partimos de una clase que contenga todos los atributos, quedaría más o menos así:

---

```python
class Producto:
    def __init__(self, referencia, tipo, nombre,
                 pvp, descripcion, productor=None,
                 distribuidor=None, isbn=None, autor=None):
        self.referencia = referencia
        self.tipo = tipo
        self.nombre = nombre
        self.pvp = pvp
        self.descripcion = descripcion
        self.productor = productor
        self.distribuidor = distribuidor
        self.isbn = isbn
        self.autor = autor
adorno = Producto('000A', 'ADORNO', 'Vaso Adornado', 15,
                  'Vaso de porcelana con dibujos')
print(adorno)
print(adorno.tipo)
print(vars(adorno))
```

---

**Salida esperada:**

```plain text
<__main__.Producto object at 0x7f7d2f34b610>
ADORNO
{'referencia': '000A', 'tipo': 'ADORNO', 'nombre': 'Vaso Adornado', 'pvp': 15, 'descripcion': 'Vaso de porcelana con dibujos', 'productor': None, 'distribuidor': None, 'isbn': None, 'autor': None}
```

---

# 📌 Superclases

> La idea de la herencia es identificar una clase base (la superclase o clase Padre) con los atributos comunes y luego crear las demás clases heredando de ella (las subclases o clases hijas) extendiendo sus campos específicos. En nuestro caso esa clase Padre o Superclase sería el Producto en sí mismo:

---

```python
class Producto:
    def __init__(self, referencia, nombre, pvp, descripcion):
        self.referencia = referencia
        self.nombre = nombre
        self.pvp = pvp
        self.descripcion = descripcion

    def __str__(self):
        return f"REFERENCIA\t {self.referencia}\n" \
               f"NOMBRE\t\t {self.nombre}\n" \
               f"PVP\t\t {self.pvp}\n" \
               f"DESCRIPCIÓN\t {self.descripcion}\n"
```

---

# 📌 Subclases

> Para heredar los atributos y métodos de una clase en otra sólo tenemos que pasarla entre paréntesis durante la definición:

---

```python
class Adorno(Producto):
    pass

adorno = Adorno(2034, "Vaso adornado", 15, "Vaso de porcelana")
print(adorno)
```

**Salida esperada:**

```plain text
REFERENCIA    2034
NOMBRE        Vaso adornado
PVP           15
DESCRIPCIÓN   Vaso de porcelana
```

---

> Como se puede apreciar es posible utilizar el comportamiento de una superclase sin definir nada en la subclase.

# 📌 Subclases con atributos adicionales

---

```python
class Alimento(Producto):
    productor = ""
    distribuidor = ""

    def __str__(self):
        return f"REFERENCIA\t {self.referencia}\n" \
               f"NOMBRE\t\t {self.nombre}\n" \
               f"PVP\t\t {self.pvp}\n" \
               f"DESCRIPCIÓN\t {self.descripcion}\n" \
               f"PRODUCTOR\t {self.productor}\n" \
               f"DISTRIBUIDOR\t {self.distribuidor}\n"

class Libro(Producto):
    isbn = ""
    autor = ""

    def __str__(self):
        return f"REFERENCIA\t {self.referencia}\n" \
               f"NOMBRE\t\t {self.nombre}\n" \
               f"PVP\t\t {self.pvp}\n" \
               f"DESCRIPCIÓN\t {self.descripcion}\n" \
               f"ISBN\t\t {self.isbn}\n" \
               f"AUTOR\t\t {self.autor}\n"
```

---

# 📌 Usar las subclases

> Para utilizarlas simplemente tendríamos que establecer los atributos después de crear los objetos:

---

```python
alimento = Alimento(2035, "Botella de Aceite de Oliva", 5, "250 ML")
alimento.productor = "La Aceitera"
alimento.distribuidor = "Distribuciones SA"
print(alimento)

libro = Libro(2036, "Cocina Mediterránea", 9, "Recetas sanas y buenas")
libro.isbn = "0-123456-78-9"
libro.autor = "Doña Juana"
print(libro)
```

**Salida esperada:**

```plain text
REFERENCIA    2035
NOMBRE        Botella de Aceite de Oliva
PVP           5
DESCRIPCIÓN   250 ML
PRODUCTOR     La Aceitera
DISTRIBUIDOR  Distribuciones SA

REFERENCIA    2036
NOMBRE        Cocina Mediterránea
PVP           9
DESCRIPCIÓN   Recetas sanas y buenas
ISBN          0-123456-78-9
AUTOR         Doña Juana
```

---

> Ejercicio 1 . Tomando como referencia el ejemplo anterior crear una Superclase llamada Vehículo con sus respectivos atributos comunes. Luego crear al menos tres subclases (con sus atributos adicionales) del tipo: Coche, Moto, Camión, Autobús. Crear por lo menos un objeto de cada subclase y muestra en pantalla los resultados.

---

# Trabajando en conjunto

> Gracias a la flexibilidad de Python podemos manejar objetos de distintas clases masivamente de una forma muy simple. Vamos a empezar creando una lista con nuestros tres productos de subclases distintas:

---

```python
productos = [adorno, alimento]
productos.append(libro)

print(productos)
```

Salida:

```python
[<__main__.Adorno object at 0x0000027EB304D150>, <__main__.Alimento object at 0x0000027EB3071F10>, <__main__.Libro object at 0x0000027EB3022150>]
```

---

Ahora si queremos recorrer todos los productos de la lista podemos usar un bucle `for`.

```python
for producto in productos:
    print(producto, "\n")
```

Salida:

```plain text
REFERENCIA      2034
NOMBRE          Vaso adornado
PVP             15
DESCRIPCIÓN     Vaso de porcelana

REFERENCIA      2035
NOMBRE          Botella de Aceite de Oliva
PVP             5
DESCRIPCIÓN     250 ML
PRODUCTOR       La Aceitera
DISTRIBUIDOR    Distribuciones SA

REFERENCIA      2036
NOMBRE          Cocina Mediterránea
PVP             9
DESCRIPCIÓN     Recetas sanas y buenas
ISBN            0-123456-78-9
AUTOR           Doña Juana
```

---

> También podemos acceder a los atributos, siempre que sean compartidos entre todos los objetos:

```python
for producto in productos:
    print(producto.referencia, producto.nombre)
```
Salida:

```plain text
2034 Vaso adornado
2035 Botella de Aceite de Oliva
2036 Cocina Mediterránea
```
---

> Si un objeto no tiene el atributo al que queremos acceder nos dará error:

```python
for producto in productos:
    print(producto.autor)
```
Salida:

```plain text
AttributeError
Cell In[7], line 2
----> 2     print(producto.autor)

AttributeError: 'Adorno' object has no attribute 'autor'
```
---

Por suerte podemos hacer una comprobación con la función `isinstance()` para determinar si una instancia es de una determinada clase y así mostrar unos atributos u otros:

```python
for producto in productos:
    if isinstance(producto, Adorno):
        print(producto.referencia, producto.nombre)
    elif isinstance(producto, Alimento):
        print(producto.referencia, producto.nombre, producto.productor)
    elif isinstance(producto, Libro):
        print(producto.referencia, producto.nombre, producto.isbn)
```

Salida:

```plain text
2034 Vaso adornado
2035 Botella de Aceite de Oliva La Aceitera
2036 Cocina Mediterránea 0-123456-78-9
```

# Ejercicios propuestos:

## Ejercicio P1. Sistema de gestión de empleados

### Enunciado

> Una empresa tecnológica necesita desarrollar un programa para gestionar la información de sus empleados. Actualmente cuenta con tres tipos de trabajadores: desarrolladores, analistas de datos y administradores de sistemas.

Debes desarrollar una estructura de clases basada en herencia que permita representar a los distintos trabajadores sin repetir atributos ni métodos comunes.

### Requisitos

1. Crear una superclase `Empleado` con los atributos `id_empleado`, `nombre`, `salario_base` y `departamento`.
2. Implementar un método `mostrar_informacion()` que muestre los datos del empleado.
3. Crear tres subclases:
- `Desarrollador`: añadir los atributos `lenguaje_principal` y `nivel`.
- `AnalistaDatos`: añadir los atributos `herramienta_bi` y `especialidad`.
- `AdministradorSistemas`: añadir los atributos `sistema_operativo` y `certificacion`.
4. Sobrescribir `mostrar_informacion()` en las tres subclases para incluir sus atributos específicos.
5. Crear al menos dos objetos de cada subclase.
6. Almacenar los seis objetos en una única lista llamada `empleados`.
7. Recorrer la lista e imprimir la información de todos los empleados.
### Salida esperada (orientativa)

```plain text
ID: E001
Nombre: Ana López
Departamento: Desarrollo
Salario base: 2800 €
Lenguaje principal: Python
Nivel: Senior

ID: E002
Nombre: Carlos Pérez
Departamento: Datos
Salario base: 2600 €
Herramienta BI: Power BI
Especialidad: Análisis de ventas

ID: E003
Nombre: Laura Gómez
Departamento: Infraestructura
Salario base: 2900 €
Sistema operativo: Linux
Certificación: AZ-104
```

La salida anterior representa únicamente tres empleados de ejemplo. Tu programa debe mostrar los seis.

---

## Ejercicio P2. Refactorización de un sistema de dispositivos IoT

### Enunciado

> Una empresa especializada en soluciones de *Smart Agriculture* ha desarrollado un programa para gestionar los dispositivos IoT instalados en diferentes explotaciones agrícolas.
El programa funciona, pero presenta un problema de diseño: **todos los tipos de sensores se representan mediante una única clase**, que contiene atributos que no corresponden a todos los dispositivos.

Tu tarea consiste en **refactorizar el código utilizando herencia**, creando una superclase y cuatro clases hijas.

### Código original que debes refactorizar

```python
class DispositivoIoT:
    def __init__(
        self,
        device_id,
        nombre,
        ubicacion,
        tipo,
        valor,
        unidad,
        profundidad=None,
        calibracion=None,
        altitud=None,
        precision=None,
        orientacion=None,
        velocidad_maxima=None,
        capacidad=None,
        nivel_bateria=None
    ):
        self.device_id = device_id
        self.nombre = nombre
        self.ubicacion = ubicacion
        self.tipo = tipo
        self.valor = valor
        self.unidad = unidad

        self.profundidad = profundidad
        self.calibracion = calibracion
        self.altitud = altitud
        self.precision = precision
        self.orientacion = orientacion
        self.velocidad_maxima = velocidad_maxima
        self.capacidad = capacidad
        self.nivel_bateria = nivel_bateria

    def mostrar_informacion(self):
        print("ID:", self.device_id)
        print("Nombre:", self.nombre)
        print("Ubicación:", self.ubicacion)
        print("Tipo:", self.tipo)
        print("Valor:", self.valor, self.unidad)

        if self.tipo == "HUMEDAD":
            print("Profundidad:", self.profundidad)
            print("Calibración:", self.calibracion)

        elif self.tipo == "TEMPERATURA":
            print("Altitud:", self.altitud)
            print("Precisión:", self.precision)

        elif self.tipo == "VIENTO":
            print("Orientación:", self.orientacion)
            print("Velocidad máxima:", self.velocidad_maxima)

        elif self.tipo == "TANQUE":
            print("Capacidad:", self.capacidad)
            print("Nivel de batería:", self.nivel_bateria)


sensor1 = DispositivoIoT(
    "DEV001", "Sensor de suelo", "Parcela A",
    "HUMEDAD", 45, "%",
    profundidad=30, calibracion="Automática"
)

sensor2 = DispositivoIoT(
    "DEV002", "Sensor ambiental", "Parcela B",
    "TEMPERATURA", 26, "°C",
    altitud=650, precision=0.5
)

sensor3 = DispositivoIoT(
    "DEV003", "Anemómetro", "Parcela C",
    "VIENTO", 18, "km/h",
    orientacion="Norte", velocidad_maxima=80
)

sensor4 = DispositivoIoT(
    "DEV004", "Tanque principal", "Parcela A",
    "TANQUE", 75, "%",
    capacidad=5000, nivel_bateria=90
)

dispositivos = [sensor1, sensor2, sensor3, sensor4]

for dispositivo in dispositivos:
    dispositivo.mostrar_informacion()
    print("-" * 40)
```

### Requisitos de refactorización

Debes transformar el programa original en una estructura de cinco clases:

![Imagen](images/clase-20-herencia-y-polimorfismo/image-001.png)

La clase `DispositivoIoT` debe contener únicamente los atributos compartidos por todos los dispositivos: `device_id`, `nombre`, `ubicacion`, `valor` y `unidad`.

También debe implementar el método `mostrar_informacion()`.

Cada subclase debe añadir exclusivamente los atributos que necesita:

| Subclase | Atributos adicionales |
| --- | --- |
| `SensorHumedad` | `profundidad`, `calibracion` |
| `SensorTemperatura` | `altitud`, `precision` |
| `SensorViento` | `orientacion`, `velocidad_maxima` |
| `SensorTanque` | `capacidad`, `nivel_bateria` |

Cada subclase debe sobrescribir el método `mostrar_informacion()` para mostrar los atributos comunes y los específicos de su dispositivo.

8. Crear al menos dos objetos de cada subclase, obteniendo un total de ocho dispositivos.
9. Almacenar todos los objetos en una única lista llamada `dispositivos`.
10. Recorrer la lista y ejecutar `mostrar_informacion()` para cada dispositivo.
11. Utilizar `isinstance()` para identificar el tipo de dispositivo y mostrar un mensaje personalizado.
12. Comprobar que los objetos no contienen atributos innecesarios utilizando `vars()`.
### Salida esperada (orientativa)

```plain text
ID: DEV001
Nombre: Sensor de suelo
Ubicación: Parcela A
Valor: 45 %
Profundidad: 30 cm
Calibración: Automática
Categoría: Sensor de humedad
----------------------------------------

ID: DEV002
Nombre: Sensor ambiental
Ubicación: Parcela B
Valor: 26 °C
Altitud: 650 m
Precisión: 0.5 °C
Categoría: Sensor de temperatura
----------------------------------------
```

**Resultado esperado:** El nuevo programa debe conservar la funcionalidad original, eliminar los atributos innecesarios y aprovechar la herencia para reducir la duplicación de código.

---

## Ejercicio P3. Gestión de recursos de un laboratorio de Big Data

### Enunciado

> Un centro de formación tecnológica necesita desarrollar una aplicación para gestionar los recursos informáticos utilizados en sus laboratorios de Big Data e Inteligencia Artificial.
El laboratorio dispone de ordenadores, servidores y dispositivos de procesamiento Edge AI.

Debes implementar un sistema basado en herencia para organizar estos recursos, consultar su información y calcular su consumo eléctrico.

### Requisitos

Desarrollar una clase `RecursoComputacional` con los siguientes atributos:

- `id_recurso`: identificador único.
- `nombre`: nombre del equipo.
- `fabricante`: fabricante del dispositivo.
- `potencia_w`: potencia eléctrica en vatios.
- `horas_uso`: horas acumuladas de funcionamiento.
La superclase debe incluir estos métodos:

- `mostrar_informacion()`: muestra los atributos comunes.
- `calcular_consumo()`: devuelve el consumo eléctrico acumulado en kWh, calculado como `(potencia_w * horas_uso) / 1000`.
| Subclase | Atributos específicos |
| --- | --- |
| `Ordenador` | `procesador`, `ram_gb`, `sistema_operativo` |
| `Servidor` | `num_cpu`, `ram_gb`, `almacenamiento_tb` |
| `DispositivoEdge` | `modelo_gpu`, `memoria_gpu_gb`, `tipo_inferencia` |

Cada subclase debe sobrescribir el método `mostrar_informacion()` para mostrar sus atributos específicos.

13. Crear al menos dos objetos de cada subclase.
14. Guardar todos los objetos en una lista `recursos`.
15. Recorrer la lista para mostrar la información de cada recurso.
16. Calcular el consumo eléctrico individual de cada dispositivo.
17. Calcular el consumo total acumulado de todos los recursos.
18. Utilizar `isinstance()` para contar cuántos objetos hay de cada subclase.
19. Identificar qué dispositivo tiene el mayor consumo eléctrico.
### Salida esperada (orientativa)

```plain text
========== LABORATORIO BIG DATA ==========

Recurso: PC-01
Tipo: Ordenador
Fabricante: Dell
Procesador: Intel Core i7
RAM: 32 GB
Sistema operativo: Windows 11
Consumo acumulado: 12.5 kWh

Recurso: SRV-01
Tipo: Servidor
Fabricante: HPE
Número de CPU: 2
RAM: 128 GB
Almacenamiento: 4 TB
Consumo acumulado: 42.0 kWh

========== RESUMEN DEL LABORATORIO ==========

Ordenadores: 2
Servidores: 2
Dispositivos Edge: 2

Consumo total: 78.5 kWh
Dispositivo de mayor consumo: SRV-01
```

> Los valores anteriores son orientativos y deben corresponder a los datos de los objetos que crees.

# Sesión 2: Polimorfismo

