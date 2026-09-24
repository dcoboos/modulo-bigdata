## PRÁCTICA 5
## Ejercicio 1 — Clasifica las fuentes

### Clasifica cada fuente como estructurada, semiestructurada o no estructurada y justifica tu respuesta:

1. Exportación diaria del ERP de compras en CSV.
2. Lecturas de temperatura de las cámaras frigoríficas enviadas cada 30 segundos en JSON.
3. Grabaciones MP3 del servicio de atención al cliente.
4. Tabla `Empleados` de la base de datos de RR. HH.
5. Logs de acceso de la tienda online.
6. Fotografías de los lineales tomadas por los reponedores.
### RESPUESTAS POR PUNTOS
1. **Clasificación estructurada** debido a que un archivo CSV esta dividido en columnas y filas de forma estructurada lo cual permitiría su importación directa e inmediata en un modelo relacional o tabla.
2. **Clasificación semiestructurada** debido a que un JSON organiza la información mediante pares clave-valor y etiquetas autodescriptivas que facilitan su procesamiento automático.
3. **No estructurada** ya que es contenido multimedia (audio binario) sin un esquema predefinido, modelo de datos relacional o etiquetas internas explícitas.
4. **Estructurada** ya que es una tabla de base de datos la cual almacena los datos en esquemas y columnas
5. **Semiestructurada** ya que los archivos log suelen almacenarse como texto libre pero siguen una estructura regular o patrón consistente (como fecha, hora, IP, endpoint HTTP y código de respuesta)
6. **No estructurada** ya que las imagenes se guardan de forma binaria

## Ejercicio 2 — Elige el formato

### Para cada escenario de Grupo Alimenta, elige el formato más adecuado y justifica la decisión:

1. Un proveedor pequeño nos envía cada semana su tarifa de precios y solo sabe trabajar con Excel.
2. Almacenar 5 años de líneas de ticket para que los analistas estudien la estacionalidad de ventas por familia de producto.
3. Tabla de socios de fidelización que se actualiza a diario y sobre la que el delegado de protección de datos exige poder ver cómo estaba hace un mes.
4. Flujo continuo de lecturas de temperatura de las cámaras frigoríficas.
5. Recepción de pedidos de compra con un gran proveedor que usa EDI.
### RESPUESTAS POR PUNTOS
1. **Formato Excel** ya que el proveedor no tiene conocimientos avanzados de informática y al ser datos pequeños podríamos almacenarlos en un CSV
2. **Apache Parquet** ya que al tratarse de un gran volumen de datos, Parquet es el formato idóneo por ser columnar, lo que permite proyectar únicamente las columnas necesarias.
3. **Delta Lake** ya que este formato aporta transacciones UPDATE,DELETE Y MERGE fiables sobre un data lake
4. **AVRO** ya que es muy eficiente para escribir registro a registro y transmitir por red.
5. **XML** ya que el proveedor usa EDI y a día de hoy muchos proveedores con EDI usan este formato.

## Ejercicio 3 — OLTP u OLAP

### Indica si cada necesidad corresponde a un sistema transaccional o analítico:

1. Aplicar un cupón de descuento en la caja.
2. Calcular la evolución de las ventas de productos ecológicos en los últimos 3 años.
3. Consultar si queda aceite de oliva en la tienda de Valencia ahora mismo.
4. Detectar qué tiendas tienen más roturas de stock los lunes.
5. Actualizar la dirección de entrega de un pedido online en curso.
### RESPUESTAS POR PUNTOS
1. **OLTP** ya que es una operación operativa e inmediata
2. **OLAP** ya que implica realizar una consulta analítica sobre un histórico masivo de datos (3 años)
3. **OLTP** ya que es una consulta puntual del estado del inventario operativo en tiempo real.
4. **OLAP** ya que requiere de una análisis de datos a gran escala
5. **OLTP** ya que requiere de una sola sentencia UPDATE a algo puntual.

### Ejercicio 4 — ¿Qué rol es responsable?

1. El informe de ventas lleva dos días sin actualizarse porque ha fallado la carga nocturna.
2. Hay que restaurar la base de datos de la tienda online tras un borrado accidental.
3. Dirección quiere un nuevo gráfico de margen por familia de producto en el cuadro de mando.
4. Atención al cliente quiere un asistente que responda "¿cuándo llega mi pedido?".
5. Hay que enmascarar los teléfonos de los socios antes de que lleguen a la capa analítica.
6. Marketing quiere saber qué socios tienen mayor probabilidad de dejar de comprar en los próximos 3 meses.
7. Se debe decidir si la plataforma se construye en Fabric, en Databricks o combinando ambos.
8. Dos departamentos presentan en el comité cifras distintas de "venta neta" para el mismo mes.
### RESPUESTAS POR PUNTOS
1. Ingeniero de datos
2. DBA
3. Analista de datos
4. Ingeniero IA
5. Ingeniero de datos
6. Científico de datos
7. Arquitecto de datos
8. Data Owner
## Ejercicio 5 : Investiga y arma un diagrama de arquitectura de capas (como el de la sección 8) con cada una de estas tecnologías:

- Databricks (no Azure Databricks)
- Microsoft Fabric. Es decir todo enteramente dentro de Fabric
- AWS
- GCP
- Herramientas Open Source ( el mas importante de todos )
- ¿Y que pasa con Snowflake , dbt y DuckDB?  ¿En que casos se utilizan? ¿En que capas se pueden incluir o con cuales otras tecnologías se puede combinar? Crear al menos 3 diagramas para este caso

<aside>

1. Para cada diagrama debes incluir el logo oficial de cada servicio o tecnología y explicar brevemente cada uno. 
2. Para cada diagrama investiga casos de éxito. 
</aside>

### RESPUESTA AL EJERICICIO
## Ejercicio 5 — Arquitecturas de Capas por Tecnología

### 1. Arquitectura Nativa en Databricks 


![DataBricks](images/databricks.png)
---

### 2. Arquitectura en Microsoft Fabric

![Microsoft Fabric](images/fabric.png)
---

### 3. Arquitectura AWS


![Amazon S3](images/aws.png)
---

### 4. Arquitectura Google Cloud Platform (GCP)

![GCP](images/gcp.png)
---

### 5. Arquitectura 100% Open Source

![Open Source](images/opensource.png)

---

### 6. Casos de Uso y Combinaciones: Snowflake, dbt y DuckDB

#### Definiciones
* **Snowflake:** Data Cloud enterprise que separa cómputo (*Virtual Warehouses*) de almacenamiento.
![Snowflake](images/snowflake.png)

* **DuckDB:** Motor de base de datos OLAP in-memory vectorial (ejecución local rápida sin servidores).
![DuckDB](images/duck.png)

* **dbt (data build tool):** Herramienta de transformación que aplica prácticas de ingeniería de software (git, CI/CD, tests) a código SQL dentro del Data Warehouse.
![dbt](images/dbt.png)
---


## EJERCICIO 6
### Tareas

# 1. Clasificación de las fuentes

| Fuente | Estructura | Tipo de sistema/origen | Tratamiento |
|---|---|---|---|
| Azure SQL Database | Estructurada | OLTP / base de datos relacional | Ingesta incremental |
| Azure Cosmos DB | Semiestructurada | NoSQL / eventos | Ingesta continua |
| Sensores IoT | Semiestructurada | Streaming | Procesamiento en tiempo real |
| CSV de proveedores | Estructurada | Archivo | Procesamiento batch |
| PDF de facturas | No estructurada | Archivo | OCR / extracción de información |
| API meteorológica | Semiestructurada | API | Procesamiento batch diario |

### Explicación

- **Estructurados:** tienen un esquema definido, como las tablas de Azure SQL o los CSV.
- **Semiestructurados:** mantienen cierta estructura mediante JSON, eventos o mensajes.
- **No estructurados:** no siguen un esquema tabular directo, como los PDF escaneados.
- **OLTP:** sistemas operacionales donde se producen las transacciones.
- **Batch:** datos procesados periódicamente.
- **Streaming:** datos procesados a medida que llegan.

---

# 2. Arquitectura propuesta

La arquitectura propuesta utiliza **Microsoft Fabric** como plataforma principal, con una arquitectura **Medallion (Bronze, Silver y Gold)**.

```text
┌──────────────────────────────────────────────────────────────┐
│                         FUENTES                              │
├──────────────────────────────────────────────────────────────┤
│ Azure SQL │ Cosmos DB │ IoT │ CSV/SFTP │ PDF │ API pública  │
└───────┬──────────┬──────────┬──────────┬────────┬───────────┘
        │          │          │          │        │
        ▼          ▼          ▼          ▼        ▼
┌──────────────────────────────────────────────────────────────┐
│                    INGESTA / ORQUESTACIÓN                    │
│                  Microsoft Fabric Data Factory               │
│             Real-Time Intelligence para streaming            │
└──────────────────────────┬───────────────────────────────────┘
                           ▼
┌──────────────────────────────────────────────────────────────┐
│                         BRONZE                               │
│              OneLake / Lakehouse - datos raw                 │
│          Conservación de los datos originales                 │
└──────────────────────────┬───────────────────────────────────┘
                           ▼
┌──────────────────────────────────────────────────────────────┐
│                         SILVER                               │
│          Limpieza + normalización + deduplicación             │
│               Enriquecimiento y validaciones                  │
└──────────────────────────┬───────────────────────────────────┘
                           ▼
┌──────────────────────────────────────────────────────────────┐
│                          GOLD                                │
│       Modelo dimensional / tablas analíticas preparadas      │
│                    para consumo empresarial                   │
└───────────────┬─────────────────────┬────────────────────────┘
                │                     │
                ▼                     ▼
        ┌───────────────┐     ┌──────────────────┐
        │   Power BI    │     │ Ciencia de datos │
        │  Dashboards   │     │ Predicción       │
        └───────────────┘     └──────────────────┘
                                      │
                                      ▼
                             ┌────────────────────┐
                             │ Microsoft Foundry  │
                             │ Asistente IA / RAG │
                             └────────────────────┘

                 Microsoft Purview
       Gobierno + catálogo + clasificación + linaje
```

## Servicios principales

| Etapa | Servicio | Función |
|---|---|---|
| Ingesta batch | Fabric Data Factory | Conectar con SQL, SFTP, API y otras fuentes |
| Streaming | Fabric Real-Time Intelligence | Procesar eventos de IoT y datos en tiempo real |
| Almacenamiento | OneLake | Almacenamiento central de la plataforma |
| Bronze | Fabric Lakehouse | Mantener datos originales |
| Silver | Fabric Lakehouse / Spark | Limpieza y transformación |
| Gold | Lakehouse / Warehouse | Modelo analítico |
| BI | Power BI | Dashboards e informes |
| OCR | Azure AI Document Intelligence | Extraer información de facturas escaneadas |
| IA | Microsoft Foundry + Azure AI Search | Asistente basado en datos y documentos |
| Gobierno | Microsoft Purview | Catálogo, clasificación y linaje |

### ¿Por qué Microsoft Fabric?

En este caso se propone Fabric porque permite reunir en una misma plataforma:

- Ingesta batch.
- Procesamiento de streaming.
- OneLake como almacenamiento central.
- Transformaciones de datos.
- Lakehouse y Warehouse.
- Power BI.
- Capacidades para ciencia de datos.
- Integración con servicios de IA.
- Gobierno y catalogación mediante Purview.

La alternativa **Databricks** también podría utilizarse, especialmente si el proyecto tuviera un peso muy elevado en ingeniería de datos y machine learning. Sin embargo, para este caso Fabric permite mantener en una plataforma integrada el almacenamiento, procesamiento, BI y consumo empresarial.

---

# 3. Formatos de almacenamiento

## Bronze

Los datos se conservan lo más cerca posible de su formato original.

| Fuente | Formato Bronze |
|---|---|
| Azure SQL | Parquet/Delta con los datos extraídos |
| Cosmos DB | JSON y/o Delta |
| IoT | JSON/Eventos y Delta |
| CSV | CSV original + conversión a Parquet/Delta |
| PDF | PDF original |
| API | JSON original + Parquet/Delta |

### Objetivo

Bronze debe permitir conservar una copia reproducible de los datos originales para poder volver a procesarlos si aparece un error en las transformaciones.

---

## Silver

Se recomienda utilizar principalmente **Delta/Parquet**.

En esta capa se realizan:

- Limpieza de datos.
- Normalización de tipos.
- Eliminación de duplicados.
- Tratamiento de valores nulos.
- Estandarización de nombres.
- Validación de reglas de negocio.
- Enriquecimiento.
- Unión de diferentes fuentes.

Ejemplo:

```text
Bronze
  ↓
JSON / CSV / SQL / IoT
  ↓
Silver
  ↓
Delta/Parquet limpio y normalizado
```

---

## Gold

En Gold se utilizan **tablas analíticas** optimizadas para consumo.

Puede utilizarse:

- Delta/Parquet para tablas del Lakehouse.
- Tablas del Warehouse para el modelo dimensional y consultas SQL.

La prioridad de Gold es que los datos sean fáciles de consultar y estén preparados para Power BI, analítica y otros consumidores.

---

# 4. Modelo estrella para ventas

Se propone una tabla de hechos `FactVentas` y varias dimensiones.

## Grano de la tabla de hechos

El grano será:

> **Una fila por línea de producto de un ticket, para una tienda y un momento determinado.**

Por ejemplo, si un ticket contiene tres productos diferentes, tendrá tres filas en `FactVentas`.

## Tabla de hechos: FactVentas

```text
FactVentas
--------------------------------
id_venta
id_fecha
id_hora
id_producto
id_tienda
id_cliente
id_promocion
cantidad
precio_unitario
importe_bruto
descuento
coste
margen
```

### Medidas principales

- Ventas.
- Unidades vendidas.
- Descuentos.
- Coste.
- Margen.
- Margen %.
- Ticket medio.

## Dimensiones

### DimFecha

```text
DimFecha
----------------
id_fecha
fecha
dia
mes
trimestre
año
dia_semana
es_festivo
```

### DimProducto

```text
DimProducto
----------------
id_producto
nombre
familia
subfamilia
marca
categoria
```

### DimTienda

```text
DimTienda
----------------
id_tienda
nombre_tienda
ciudad
provincia
formato
superficie
```

### DimCliente

```text
DimCliente
----------------
id_cliente
segmento
tipo_cliente
```

> Los datos personales como nombre, teléfono o email no son necesarios para el modelo analítico de ventas y deben evitarse en Gold cuando no sean necesarios.

### DimPromocion

```text
DimPromocion
----------------
id_promocion
nombre
tipo
fecha_inicio
fecha_fin
descuento
```

### Esquema

```text
             DimFecha
                │
                │
DimProducto ── FactVentas ── DimTienda
                │
                │
          DimCliente
                │
                │
          DimPromocion
```

---

# 5. Asignación de responsabilidades

| Rol | Responsabilidad en el proyecto |
|---|---|
| Arquitecto de datos | Diseñar la arquitectura general y seleccionar tecnologías |
| Ingeniero de datos | Implementar ingestas, pipelines, almacenamiento y transformaciones |
| Analista de datos | Crear KPIs, consultas y dashboards |
| Analytics Engineer | Diseñar y validar el modelo Gold y las reglas de calidad |
| Científico de datos | Crear el modelo de predicción de demanda |
| Ingeniero de IA | Construir el asistente de atención al cliente |
| Administrador/Gobierno de datos | Gestionar permisos, catálogo, clasificación, seguridad y políticas |

---

# 6. Analytics Engineer — Rotura de stock y calidad

## Definición de rotura de stock

Para este proyecto se define una **rotura de stock** como:

> Situación en la que un producto activo para la venta en una tienda presenta un stock disponible igual o inferior a cero durante un periodo en el que la tienda está operativa y existe demanda o disponibilidad esperada del producto.

Esta definición debe convertirse en una regla de negocio común para que todos los informes utilicen el mismo criterio.

## Test de calidad 1 — Integridad referencial

Todos los productos existentes en `FactVentas` deben existir en `DimProducto`.

```sql
SELECT COUNT(*) AS errores
FROM FactVentas f
LEFT JOIN DimProducto p
    ON f.id_producto = p.id_producto
WHERE p.id_producto IS NULL;
```

Resultado esperado:

```text
errores = 0
```

## Test de calidad 2 — Coherencia del importe

El importe bruto debe ser coherente con la cantidad y el precio unitario.

```sql
SELECT COUNT(*) AS errores
FROM FactVentas
WHERE cantidad <= 0
   OR precio_unitario < 0
   OR ABS(importe_bruto - (cantidad * precio_unitario)) > 0.01;
```

Resultado esperado:

```text
errores = 0
```

Las devoluciones o ajustes negativos deben identificarse explícitamente mediante una regla de negocio específica.

---

# 7. Ciencia de datos — Predicción de demanda

Para entrenar el modelo se necesita combinar información histórica de ventas, stock y variables externas.

## Tabla de entrenamiento

Se puede crear una tabla como `ML_Demand_Training`.

```text
ML_Demand_Training
---------------------------------------
fecha
id_producto
id_tienda
ventas
stock
rotura_stock
precio
descuento
promocion
temperatura
lluvia
festivo
dia_semana
mes
ventas_ultimos_7_dias
ventas_ultimos_14_dias
ventas_ultimos_28_dias
```

## Variables importantes

### Históricas

- Ventas anteriores.
- Unidades vendidas.
- Stock disponible.
- Roturas de stock.
- Precios.
- Descuentos.
- Promociones.

### Temporales

- Día de la semana.
- Mes.
- Festivos.
- Temporada.

### Externas

- Temperatura.
- Lluvia.
- Otros datos meteorológicos.

Estas variables son especialmente relevantes para productos frescos porque la demanda puede cambiar según la época del año, el clima, promociones y comportamiento histórico.

## Resultado de las predicciones

Las predicciones pueden almacenarse en una tabla Gold:

```text
FactPrediccionDemanda
---------------------------------------
fecha_ejecucion
fecha_objetivo
id_producto
id_tienda
demanda_predicha
intervalo_min
intervalo_max
modelo
version_modelo
```

El flujo sería:

```text
Gold histórico
      ↓
Modelo de Machine Learning
      ↓
Predicción de demanda
      ↓
FactPrediccionDemanda
      ↓
Power BI / operaciones
```

De esta forma las predicciones quedan disponibles para análisis y para apoyar las decisiones de compra y reposición.

---

# 8. Gobierno de datos y datos personales

Supongamos que los datos de proveedores incluyen:

- Nombre.
- Teléfono.
- Email.

## Bronze

En Bronze se pueden conservar los datos originales porque esta capa tiene como objetivo preservar la información recibida.

Sin embargo:

- El acceso debe estar restringido.
- Los datos deben estar protegidos.
- Debe existir auditoría.
- Deben clasificarse los datos sensibles/personales.
- Solo determinados roles deben acceder a la información completa.

## Silver

En Silver se debe aplicar:

- Minimización.
- Normalización.
- Pseudonimización cuando sea posible.
- Eliminación de información que no sea necesaria.

Por ejemplo:

```text
Nombre       → eliminar o restringir
Teléfono     → eliminar o restringir
Email        → eliminar o restringir
Proveedor    → id_proveedor
```

## Gold

Gold debe contener únicamente la información necesaria para el análisis.

Por ejemplo:

```text
DimProveedor
----------------------
id_proveedor
categoria
segmento
pais
```

No sería necesario incluir nombre, teléfono o email si el dashboard no necesita esos datos.

## Papel de Microsoft Purview

Microsoft Purview se utiliza para:

- Catalogar los datos.
- Clasificar información.
- Identificar datos personales.
- Facilitar el descubrimiento de activos.
- Gestionar metadatos.
- Analizar el linaje de los datos.
- Facilitar el gobierno y cumplimiento de políticas.

---

# 9. Inteligencia artificial — Asistente de atención al cliente

El asistente debe poder responder preguntas como:

```text
"¿Dónde está mi pedido?"
"¿Cuándo recibiré mi pedido?"
"¿Qué productos contiene mi pedido?"
"¿Puedo cancelar mi pedido?"
```

## Datos necesarios

### Datos transaccionales

- Clientes.
- Pedidos.
- Líneas de pedido.
- Productos.
- Estado del pedido.
- Información de envío.
- Número de seguimiento.
- Fechas de preparación y entrega.

### Documentación

También necesita información documental:

- Preguntas frecuentes.
- Política de devoluciones.
- Condiciones de entrega.
- Política de cancelaciones.
- Condiciones de compra.
- Información de productos.

## Arquitectura del asistente

```text
                  CLIENTE
                     │
                     ▼
            Microsoft Foundry
                     │
                     ▼
             Azure AI Search
                 / RAG
                /       \
               ▼         ▼
      Datos estructurados  Documentación
        de pedidos         FAQ / políticas
               \           /
                \         /
                 ▼       ▼
                 RESPUESTA
```

El asistente debe combinar información estructurada de los pedidos con documentación empresarial.

## Requisitos de calidad

Como ingeniero de datos, hay que garantizar:

### 1. Frescura

El estado de un pedido debe actualizarse con suficiente rapidez para evitar respuestas obsoletas.

### 2. Identificadores únicos

Cada pedido debe tener un identificador único.

### 3. Integridad referencial

Un pedido debe corresponder a un cliente válido y sus líneas deben corresponder a productos existentes.

### 4. Calidad documental

Los documentos utilizados por el asistente deben:

- Tener una versión identificable.
- Tener propietario.
- Estar actualizados.
- No estar duplicados.
- Ser documentos aprobados.

### 5. Seguridad

El asistente debe verificar la identidad del cliente y evitar que un usuario pueda consultar información perteneciente a otro cliente.

---

# 10. Gobierno transversal

Microsoft Purview debe estar presente transversalmente en toda la arquitectura.

```text
                         MICROSOFT PURVIEW
                  Gobierno + catálogo + linaje
                              │
      ┌───────────────────────┼────────────────────────┐
      │                       │                        │
      ▼                       ▼                        ▼
   BRONZE                   SILVER                    GOLD
      │                       │                        │
      └─────────────── Datos gobernados ───────────────┘
```

Las principales funciones son:

- Catálogo de datos.
- Clasificación.
- Linaje.
- Descubrimiento.
- Identificación de información sensible.
- Gobierno de activos.
- Trazabilidad de los datos.

---

# 11. Resumen de la arquitectura final

```text
FUENTES
│
├── Azure SQL Database
├── Azure Cosmos DB
├── IoT
├── CSV / SFTP
├── PDF
└── API pública
        │
        ▼
┌─────────────────────────────┐
│     MICROSOFT FABRIC        │
│                             │
│ Data Factory                │
│ Real-Time Intelligence      │
└──────────────┬──────────────┘
               │
               ▼
        ┌─────────────┐
        │   BRONZE    │
        │   OneLake   │
        └──────┬──────┘
               │
               ▼
        ┌─────────────┐
        │   SILVER    │
        │ Limpieza    │
        │ Normalización│
        └──────┬──────┘
               │
               ▼
        ┌─────────────┐
        │    GOLD     │
        │ Star Schema │
        └──────┬──────┘
               │
       ┌───────┼───────────┐
       │       │           │
       ▼       ▼           ▼
    Power BI  ML       Foundry + RAG
       │       │           │
       ▼       ▼           ▼
   Dashboard Predicción  Asistente IA

               ▲
               │
        Microsoft Purview
        Gobierno y linaje
```

---

![Arquitectura de datos de Grupo Alimenta](images/arquitectura-grupo-alimenta.png)

## EJERCICIO 7. Repaso de conceptos

1. Un fichero donde cada evento puede tener campos distintos y anidados es un ejemplo de dato:
B) Semiestructurado
2. ¿Qué formato almacena juntos los valores de cada columna y es el estándar de facto de los lakehouses?
c) Parquet 
3. ¿Qué aporta Delta Lake sobre Parquet?
b) Un registro de transacciones con ACID y versionado  
4. Si una transacción crea un pedido pero falla la reserva de stock y se deshace todo, se está garantizando la:
b) Atomicidad
5. En el patrón ELT, las transformaciones se realizan:
c) En el sistema de destino 
6. ¿Qué capa de la arquitectura medallón contiene datos limpios, deduplicados y con tipos estandarizados?
b) Silver
7. ¿Qué rol es el responsable de monitorizar que los pipelines de carga se ejecutan correctamente?
c) Ingeniero de datos
8. ¿Qué característica de Azure Storage permite usarlo como data lake?
c) Espacio de nombres jerárquico sobre Blob
9. ¿Cuál es la opción recomendada de orquestación cuando todo el trabajo de datos se realiza dentro de Microsoft Fabric?
b) Fabric Data Factory
10. ¿Qué servicio usarías para trazar el linaje de un dato desde el TPV hasta un informe de Power BI?
c) Microsoft Purview
11. Microsoft Fabric se ofrece como:
c) SaaS
12. Una empresa necesita detectar en tiempo real cámaras frigoríficas que superan un umbral de temperatura. ¿Qué servicio encaja mejor?
b) Azure Stream Analytics
13. ¿Qué rol es responsable de que la métrica "venta neta" tenga una única definición oficial, probada y documentada?
b) Analytics engineer
14. ¿Qué rol construiría un modelo para predecir qué clientes dejarán de comprar en los próximos meses?
c) Científico de datos
15. ¿Qué rol decide si la plataforma de la empresa se organiza por dominios y qué servicios se usan en cada capa?
a) Arquitecto de datos