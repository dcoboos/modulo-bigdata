# Ejercicio 2: **Azure Cosmos DB for NoSQL hacia Azure Data Lake Storage Gen2**

> **Estado: práctica pendiente de completar en Azure.** Este archivo es la guía de ejecución basada en el enunciado local; los resultados, métricas y estados Succeeded descritos son esperados o ejemplos del material, no resultados verificados de esta sesión. Las capturas del material original no se presentan como evidencias propias.
>
> Fecha de preparación: 23/11/2026. Fuente: [clase-23-introd-a-big-data.md](teoria/clase-23-introd-a-big-data.md).

## Evidencias de esta sesión

Despliegue de infraestructura completado y verificado en Azure: `CustomDeployment-20261123191639`, grupo `rg-practica2`. Se han creado Cosmos DB, Storage, Data Factory y los componentes de la canalización. La importación de los 30 eventos y la ejecución de la copia siguen pendientes; no hay todavía un resultado Succeeded de la canalización.

![Despliegue completado en Azure](capturas/EJER2/05-despliegue-completado.png)


Este ejercicio sigue esta arquitectura:

La implementación final será:

---

# **¿Qué representa Azure Cosmos DB?**

# **Decisión de arquitectura**

# **Fase 1. Crear Azure Cosmos DB for NoSQL**

## **Paso 1. Crear el grupo de recursos**

1. Acceder a Azure Portal.
2. Buscar:
```plain text
Resource groups
```
3. Seleccionar **Create**.
4. Configurar:
```plain text
Nombre: rg-practica2
Región: una región permitida por la suscripción
```
5. Seleccionar **Review + create**.
6. Seleccionar **Create**.
---

## **Paso 2. Crear la cuenta de Azure Cosmos DB**

7. En la barra de búsqueda del portal, escribir: `Azure Cosmos DB`
8. Seleccionar el servicio **Azure Cosmos DB**.
9. Seleccionar **Create**.
10. En la pantalla de selección de API, elegir: `Azure Cosmos DB for NoSQL`
11. Seleccionar **Create** dentro de la opción NoSQL recomendada.
> No debe seleccionarse la API de MongoDB, Cassandra, Gremlin ni Table. El conector que se utilizará en Data Factory será **Azure Cosmos DB for NoSQL**.

---

## **Paso 3. Configurar la cuenta**

Configurar:

```plain text
Workload type: Learning
Subscription: Azure for Students
Resource group: rg-practica2
Account name: cosmos-practica2
Location: la misma región utilizada para la práctica
Availability Zones: Disable
Capacity mode: Provisioned throughput
Apply Free Tier Discount: Apply
Limit total account throughput: Activado
```

Pulsar en: Next: `Global Distribution`

Dejar ambas opciones desactivadas.

> **Multi-region Writes** está pensado para aplicaciones globales que necesitan escribir localmente desde varias regiones y mantener alta disponibilidad frente a fallos regionales; no es necesario para este laboratorio.
> 

Continúa con **Next: Networking**.

### Para simplificar el ejercicio:

```plain text
Connectivity methot: All networks
Conection Security Setting: TLS 1.2
```

> En producción se recomienda utilizar identidad administrada, redes privadas, endpoints privados y el principio de mínimo privilegio.

Pulsar en Next: **Backup Policy**

Pulsar en: Security

Pulsar en Review + create y luego Create

---

# **Fase 2. Crear el modelo documental**

## **2.1 Modelo lógico**

El modelo de la práctica es:

```plain text
Cuenta Cosmos DB
└── Base de datos: db-eventos
    └── Contenedor: eventos
        └── Documentos JSON
```

No existen tablas, claves foráneas ni joins relacionales. La unidad básica es un documento.

## **2.2 Granularidad**

La granularidad será:

> Una fila lógica o documento representa un evento producido por un usuario en un instante determinado.

Ejemplos:

- una visualización de página;
- un clic;
- una búsqueda;
- añadir un producto al carrito;
- una compra;
- un error de aplicación;
- abrir un chat;
- iniciar sesión.
Una misma persona puede generar muchos documentos.

```plain text
Usuario 1 ─────── N Eventos
```

---

## **2.3 Diseño de la clave de partición**

La clave de partición será: `/usuario_id`.Esto significa que Cosmos DB agrupa lógicamente los eventos según el valor de `usuario_id`.

Ejemplos:

```plain text
u001
u002
u003
```

La elección es razonable para el laboratorio porque:

- todos los documentos tienen `usuario_id`;
- existen varios usuarios;
- permite consultar la actividad de un usuario;
- distribuye los documentos entre diferentes valores de partición.
> En un entorno real, la clave de partición debe evaluarse según:
- volumen esperado;
- cardinalidad;
- distribución de escritura;
- consultas frecuentes;
- tamaño máximo por partición lógica;
- estabilidad del valor;
- necesidad de transacciones por partición.

> La clave de partición no debe elegirse solo porque un campo “parece importante”. Debe responder al patrón de acceso y distribución de la carga.

---

## **2.4 Esquema flexible**

Todos los documentos comparten algunos campos:

| **Campo** | **Descripción** |
| --- | --- |
| `id` | Identificador único del documento |
| `usuario_id` | Usuario que genera el evento |
| `evento` | Tipo de evento |
| `pagina` | Página o recurso asociado |
| `fecha` | Momento del evento en formato ISO 8601 |
| `dispositivo` | Tipo de dispositivo |
| `navegador` | Navegador utilizado |
| `canal` | Canal de adquisición o acceso |

Otros campos aparecen solo cuando son necesarios:

- `producto_id`;
- `cantidad`;
- `pedido_id`;
- `importe`;
- `moneda`;
- `campania`;
- `termino`;
- `resultados`;
- `error`;
- `contexto`;
- `duracion_ms`;
- `resultado`;
- `motivo`;
- `red_social`.
Esta variación permite observar una característica importante de un modelo documental:

> No todos los documentos tienen que poseer exactamente las mismas propiedades.

---

## **Paso 1. Crear la base de datos y el contenedor**

12. Abrir Cosmos DB.
13. Seleccionar **Data Explorer**.
14. Seleccionar **New Container**.
15. Configurar:
| Campo | Valor |
| --- | --- |
| **Id. de base de datos** | Crear nuevo → `db-eventos` |
| **Container id** | `eventos` |
| **Clave de partición** | `/usuario_id` |
| **Container throughput** | **Manual** |
| **RU/s** | `400` |
| **Claves únicas** | No añadir |
| **Almacén analítico** | **Desactivado** |

> 💡 Los **400 RU/s** son el mínimo admitido para un contenedor con rendimiento manual y son suficientes para este laboratorio. Como activaste Free Tier, los primeros **1000 RU/s** y **25 GB** de la cuenta están incluidos, siempre que no superes esos límites.
En la clave de partición escribe exactamente:

```plain text
/usuario_id
```

Incluye la barra inicial. No pulses **Agregar clave de partición jerárquica**. Todos los documentos de la práctica contendrán `usuario_id`, por ejemplo:

```json
{
  "id":"evt-0001",
  "usuario_id":"u001",
  "evento":"page_view"
}
```

Cosmos DB utiliza la clave de partición para distribuir los documentos y el consumo de rendimiento entre particiones lógicas.

Deja **Almacén analítico: Desactivado**, porque el ejercicio extraerá los documentos mediante **Azure Data Factory** hacia ADLS Gen2. El almacén analítico se utiliza para integraciones analíticas específicas y no es necesario para esta copia.

No modifiques:

```plain text
Claves únicas
Directiva de búsqueda de texto completo
Avanzado
```

Pulsa en Aceptar.

---

## **Paso 2. Preparar los documentos de ejemplo**

Crear un archivo local llamado:

```plain text
eventos_web.json
```

Copiar en él el siguiente contenido:

Archivo preparado: [eventos_web.json](ejercicios/EJER2/eventos_web.json), con los 30 documentos del enunciado. Su carga en Cosmos DB está pendiente.

Este archivo contiene **30 documentos**.

Se han introducido diferencias de esquema de forma intencionada. Por ejemplo:

- los eventos de compra incluyen `pedido_id`, `importe` y `moneda`;
- los eventos de búsqueda incluyen `termino` y `resultados`;
- los errores incluyen un objeto anidado llamado `error`;
- algunos eventos incluyen un objeto `contexto`;
- otros incluyen datos de campaña o red social.
---

## **Paso 3. Cargar los documentos**

### **Ruta recomendada: Upload Item**

16. En Data Explorer, expandir:
```plain text
db-eventos
└── eventos
```
17. Seleccionar **Items**.
18. Seleccionar **Upload Item**.
19. Elegir:
```plain text
eventos_web.json
```

Pulsar en Upload

20. Esperar a que termine la carga.
21. Pulsar **Refresh** si los elementos no aparecen inmediatamente.
El resultado esperado es: `30 items`

---

## **Paso 4. Validar la carga de documentos**

Seleccionar **New SQL Query**.

### **Comprobación 1. Número total de documentos**

```sql
SELECT VALUE COUNT(1)
FROM c
```

### **Comprobación 2. Mostrar documentos**

```sql
SELECT *
FROM c
```

Debe aparecer una colección de documentos JSON.

---

### **Comprobación 3. Consultar un usuario**

```sql
SELECT *
FROM c
WHERE c.usuario_id = "u001"
```

Resultado esperado: cuatro eventos del usuario `u001`.

---

### **Comprobación 4. Consultar clics**

```sql
SELECT
    c.id,
    c.usuario_id,
    c.pagina,
    c.fecha,
    c.producto_id
FROM c
WHERE c.evento = "click"
```

---

### **Comprobación 5. Contar por tipo de evento**

```sql
SELECT
    c.evento,
    COUNT(1) AS numero_eventos
FROM c
GROUP BY c.evento
```

---

### **Comprobación 6. Revisar campos opcionales**

```sql
SELECT
    c.id,
    c.evento,
    c.campania,
    c.error,
    c.contexto,
    c.importe
FROM c
WHERE
    IS_DEFINED(c.campania)
    OR IS_DEFINED(c.error)
    OR IS_DEFINED(c.contexto)
    OR IS_DEFINED(c.importe)
```

Esta consulta permite comprobar que el contenedor admite documentos con estructuras diferentes.

---

### **Comprobación 7. Validar fechas**

Las fechas se almacenan como cadenas ISO 8601:

```plain text
2024-01-10T10:00:00Z
```

JSON no dispone de un tipo fecha nativo. Por ello, se recomienda guardar fechas como texto ISO 8601 para facilitar:

- ordenación;
- filtrado;
- comparación;
- interoperabilidad;
- interpretación en herramientas analíticas.
```sql
SELECT VALUE c.fecha
FROM c
WHERE IS_DEFINED(c.fecha)
ORDER BY c.fecha ASC
```

# **Fase 3. Crear Azure Data Lake Storage Gen2**

ADLS Gen2 se implementa mediante una cuenta de almacenamiento con el espacio de nombres jerárquico habilitado.

Esto permite trabajar con una estructura de directorios como:

```plain text
datalake/
└── raw/
    └── eventos/
        └── fecha_carga=2026-07-01/
            └── eventos_20260701_153000.json
```

---

## **Paso 1. Crear la cuenta de almacenamiento**

22. Buscar: `Storage accounts`
23. Seleccionar **Create**.
24. Configurar:
```plain text
Resource group: rg-practica2
Storage account name: storagepractica2
Region: la misma región
Primary service: Azure Blob Storage or Azure Data Lake Storage Gen2
Performance: Standard
Redundancy: LRS
```

25. Antes de crear el recurso, abrir la pestaña **Advanced y activar **`Enable hierarchical namespace`
26. Mantener:
```plain text
SFTP: Disabled
NFS v3: Disabled
Access tier: Hot
```

> 💡 Lo más importante es mantener activado **Enable hierarchical namespace**. Esa opción convierte la cuenta de almacenamiento en una cuenta con capacidades de **Azure Data Lake Storage Gen2**, permitiendo organizar los archivos mediante directorios y subdirectorios como `raw/eventos/`.
Selecciona **Hot** porque durante el laboratorio Azure Data Factory escribirá los archivos y probablemente accederás a ellos varias veces para validarlos. El nivel Hot está optimizado para datos consultados o modificados con frecuencia y tiene menores costes de acceso que Cool o Cold.

No necesitas habilitar **SFTP**, **NFS v3** ni opciones de Azure Files, porque el ejercicio utilizará el conector de ADLS Gen2 de Azure Data Factory, no transferencias SFTP ni montajes NFS.

27. Seleccionar **Review + create**. Luego pulsar en Create.
28. Cuando termine, seleccionar **Go to resource**.
> El espacio de nombres jerárquico es necesario para trabajar con rutas de Data Lake de forma natural.
---

## **Paso 2. Crear el contenedor**

29. Abrir la cuenta de almacenamiento.
30. Acceder a **Storage browser**.
31. Seleccionar **Blob containers**.
32. Seleccionar **Add container**.
33. Configurar:
```plain text
Name: datalake
Anonymous access level: Private
```

34. Seleccionar **Create**.
---

## **Paso 3. Crear la estructura inicial**

Dentro del contenedor `datalake`:

35. Seleccionar **Add directory**.
36. Crear:
```plain text
raw
```

37. Entrar en `raw`.
38. Crear:
```plain text
eventos
```

La estructura inicial será:

```plain text
datalake/
└── raw/
    └── eventos/
```

Azure Data Factory creará después las carpetas de fecha.

# **Fase 4. Crear Azure Data Factory**

---

## **Paso 1. Crear Data Factory**

39. Buscar: `Data factories`
40. Seleccionar `Data factories V2` 
41. **Pulsar en Create**.
42. Configurar:
```plain text
Resource group: rg-practica2
Name: adf-practica2
Region: la misma región
Version: V2
```

43. No es obligatorio configurar Git.
44. Seleccionar **Review + create**.
45. Seleccionar **Create**.
46. Esperar a que termine el despliegue.
47. Seleccionar **Go to resource**.
48. Seleccionar **Launch Studio**.
# **Fase 5. Autorizar a Data Factory sobre ADLS Gen2**

Data Factory dispone de una identidad administrada. Esta identidad podrá escribir en ADLS Gen2 sin almacenar una clave de la cuenta de almacenamiento dentro del pipeline.

---

## **Asignar el rol Storage Blob Data Contributor**

49. Mantener Data Factory Studio abierto en una pestaña.
50. Abrir otra pestaña de Azure Portal.
51. Abrir: `storagepractica2`
52. Seleccionar:
```plain text
Access control (IAM)
```

53. Seleccionar:
```plain text
Add → Add role assignment
```

54. Buscar y seleccionar:
```plain text
Storage Blob Data Contributor
```

55. Seleccionar **Next**.
56. En **Assign access to**, seleccionar:
```plain text
Managed identity
```

57. Seleccionar **Select members**.
58. Configurar:
```plain text
Managed identity: Data factory
Select: adf-practica2
```

59. Confirmar la selección.
60. Pulsar en Select.
61. Pulsar en Next.
62. Seleccionar **Review + assign**.
63. Seleccionar nuevamente **Review + assign**.
64. Esperar uno o dos minutos para que el permiso se propague.
Este rol permite a Data Factory:

- crear directorios;
- crear archivos;
- escribir blobs;
- actualizar blobs;
- eliminar blobs cuando proceda.
> En un entorno de producción, el acceso de Azure Data Factory debería limitarse a los directorios estrictamente necesarios. Mediante ACL de ADLS Gen2 puede concederse a su identidad administrada permiso para atravesar la jerarquía y escribir únicamente en `datalake/raw/eventos/`, evitando el acceso al resto de los datos del Data Lake.

> 💡 En producción no conviene conceder a Azure Data Factory permisos amplios sobre toda la cuenta de almacenamiento. Lo recomendable es aplicar el principio de **mínimo privilegio**: permitir que la identidad administrada de Data Factory acceda únicamente a la ruta que necesita, por ejemplo:
```plain text
datalake/raw/eventos/
```

Para conseguirlo, pueden utilizarse las **ACL de ADLS Gen2**, que permiten definir permisos de lectura, escritura y ejecución sobre directorios y archivos concretos. Por ejemplo:

```plain text
datalake/              → Execute
datalake/raw/          → Execute
datalake/raw/eventos/  → Read + Write + Execute
```

El permiso **Execute** en los directorios superiores permite atravesar la ruta, mientras que **Write + Execute** en `raw/eventos/` permite crear archivos y subdirectorios. Puede añadirse **Read** si Data Factory también necesita consultar o enumerar el contenido.

También puede configurarse una **ACL predeterminada** en `raw/eventos/` para que los nuevos archivos y carpetas creados hereden automáticamente los permisos establecidos

# **Fase 6. Crear el Linked Service de Azure Cosmos DB**

> Un Linked Service define la conexión entre Data Factory y un servicio externo. En esta fase se crea la conexión con la fuente.

---

## **Paso 1. Abrir Linked Services**

En Data Factory Studio:

65. Seleccionar **Manage**.
66. Seleccionar **Linked services**.
67. Seleccionar **New**.
68. Buscar:
```plain text
Azure Cosmos DB for NoSQL
```
69. Seleccionar el conector.
70. Seleccionar **Continue**.
> No seleccionar “Azure Cosmos DB for MongoDB”.

---

## **Paso 2. Obtener la clave de Cosmos DB**

En otra pestaña del portal:

71. Abrir la cuenta de Cosmos DB.
72. Seleccionar **Keys**.
73. Localizar:
```plain text
URI
PRIMARY KEY
PRIMARY CONNECTION STRING
```
Para esta práctica se puede utilizar autenticación por clave.

> No compartir la clave, no incluirla en capturas públicas y no pegarla en documentos de entrega.

---

## **Paso 3. Configurar el Linked Service**

Vuelve a ADF Studio:

Configurar:

```plain text
Name: ls_cosmos_eventos
Connect via integration runtime: AutoResolveIntegrationRuntime
Authentication type: Account key
Account selection method: From Azure subscription
Azure subscription: la suscripción del curso
Azure Cosmos DB account name: cosmos-practica2
Database name: db-eventos
```

Si la interfaz solicita una clave o cadena de conexión:

```plain text
Account key: PRIMARY KEY
```

o seleccionar la cuenta desde la suscripción.

74. Seleccionar **Test connection**.
75. Resultado esperado:
```plain text
Connection successful
```

76. Seleccionar **Create**.
# **Fase 7. Crear el Linked Service de ADLS Gen2**

> Los mismos pasos de la fase 6.

77. En Data Factory Studio, abrir:
```plain text
Manage → Linked services
```
78. Seleccionar **New**.
79. Buscar:
```plain text
Azure Data Lake Storage Gen2
```
80. Seleccionar el conector.
81. Seleccionar **Continue**.
82. Configurar:
```plain text
Name: ls_adls_practica2
Authentication type:  System-assigned managed identity
Account selection method: From Azure subscription
Azure subscription: la suscripción del curso
Storage account name: storagepractica2
Test connection: To linked service
```

83. Seleccionar **Test connection**.
84. Resultado esperado:
```plain text
Connection successful
```

85. Seleccionar **Create**.
86. Luego Vallidate All y despues Publish all.
# **Fase 8. Crear el dataset de origen**

> El dataset identifica el contenedor concreto que Data Factory leerá.

---

## **Paso 1. Crear el dataset**

87. Abrir **Author**.
88. Seleccionar **Datasets**.
89. Seleccionar **New dataset**.
90. Buscar:
```plain text
Azure Cosmos DB for NoSQL
```
91. Seleccionar el dataset.
92. Seleccionar **Continue**.
93. Configurar:
```plain text
Name: ds_cosmos_eventos
Linked service: ls_cosmos_eventos
Collection name / Container: eventos
Import Schema: None
```

> Selecciona **None** porque Cosmos DB es documental y los eventos pueden tener campos diferentes. En esta práctica queremos copiar los documentos hacia la zona `raw` sin imponer un esquema fijo ni crear un mapeo cerrado. El conector de Cosmos DB permite exportar los documentos JSON tal como están y trabajar con un esquema vacío.

94. Seleccionar **OK**.
95. Antes de publicarlo, haz esta comprobación:
1. Pulsa **Preview data**.
2. Verifica que aparecen los documentos del contenedor `eventos`.
También pueden aparecer campos opcionales.

> Si aparecen propiedades técnicas de Cosmos DB, como `_ts` o `_etag`, deben interpretarse como metadatos del sistema y no como campos funcionales del evento.
3. Pulsa **Validate all**.
4. Si la validación termina sin errores, pulsa **Publish all** y confirma con **Publish**.
```plain text
Preview data
      ↓
Validate all
      ↓
Publish all
```

---

# **Fase 9. Crear el dataset de destino**

> El destino será un archivo JSON en ADLS Gen2.

---

## **Paso 1. Crear el dataset JSON**

96. En **Author**, seleccionar **Datasets**.
97. Seleccionar **New dataset**.
98. Seleccionar:
```plain text
Azure Data Lake Storage Gen2
```

99. Elegir el formato:
```plain text
JSON
```

100. Seleccionar **Continue**.
101. Configurar:
```plain text
Name: ds_adls_raw_eventos_json
Linked service: ls_adls_practica2
File system: datalake
Directory: vacío inicialmente
File: vacío inicialmente
Import schema: None
```

102. Seleccionar **OK**.
---

## **Paso 2. Crear los parámetros del dataset**

Abrir la pestaña **Parameters**.

Crear: `pDirectorio`.Tipo: `String`

Crear: `pArchivo` .Tipo: `String`

---

## **Paso 3. Parametrizar la ruta**

Abrir la pestaña **Connection**. En **Directory**, seleccionar **Add dynamic content** e introducir: `@dataset().pDirectorio`

En **File name**, seleccionar **Add dynamic content** e introducir: `@dataset().pArchivo`

---

103. Seleccionar **Validate all**;
104. corregir cualquier error;
105. seleccionar **Publish all**.
# **Fase 10. Crear el pipeline**

## **Paso 1. Crear el pipeline**

106. En **Author**, seleccionar **Pipelines**.
107. Seleccionar **New pipeline**.
108. Cambiar el nombre a:
```plain text
pl_cosmos_eventos_to_adls_raw
```

---

## **Paso 2. Añadir la actividad Copy**

109. En Activities, buscar:
```plain text
Copy data
```

110. Arrastrar la actividad al lienzo.
111. En la pestaña **General**, cambiar el nombre a:
```plain text
cp_eventos_to_raw
```

---

## **Paso 3. Configurar el origen**

112. Abrir la pestaña **Source**.
113. Seleccionar:
```plain text
Source dataset: ds_cosmos_eventos
```

> 
Como el objetivo es conservar los documentos en la zona `raw` con la máxima fidelidad posible, conviene que valores como:

```plain text
"fecha":"2024-01-10T10:00:00Z"
```

sigan tratándose como cadenas JSON y no se interpreten automáticamente como un tipo fecha durante la copia. La propiedad `detectDatetime` controla precisamente esa detección y su valor predeterminado es `true`.


Seleccionar **Container** significa que se leerán los documentos del contenedor completo. No necesitas una consulta personalizada en esta primera carga. Azure Data Factory permite exportar los documentos de Cosmos DB hacia un destino JSON sin imponer un esquema tabular

Antes de continuar, pulsa **Preview data** y verifica que aparecen los documentos. 

Después pasa a **Sink**, donde seleccionarás `ds_adls_raw_eventos_json` e introducirás los valores de los parámetros del directorio y del archivo. No configures nada en **Mapping** para esta copia sin transformación.
---

## **Paso 4. Configurar el destino**

114. Abrir la pestaña **Sink**.
115. Seleccionar:
```plain text
Sink dataset: ds_adls_raw_eventos_json
```

Aparecerán los parámetros del dataset.

- **pDirectorio**
En Value, seleccionar **Add dynamic content** e introducir:

```plain text
@concat(
    'raw/eventos/fecha_carga=',
    formatDateTime(utcNow(),'yyyy-MM-dd')
)
```

- **pArchivo**
En Value, seleccionar **Add dynamic content** e introducir:

```plain text
@concat(
    'eventos_',
    formatDateTime(utcNow(),'yyyyMMdd_HHmmss'),
    '.json'
)
```

La ruta resultante será similar a:

```plain text
datalake/
└── raw/
    └── eventos/
        └── fecha_carga=2026-07-01/
            └── eventos_20260701_153000.json
```

---

## **Paso 5. Revisar el mapeo**

Abrir la pestaña **Mapping**. Para esta práctica:

```plain text
No definir un mapeo explícito
```

La finalidad es realizar una copia de documentos JSON con esquema flexible. 

No seleccionar un conjunto cerrado de columnas.

No renombrar propiedades.

No eliminar campos.

No convertir tipos.

> En el Ejercicio 1 era razonable importar el esquema porque el origen era una vista relacional estable. En este ejercicio se evita fijar el esquema para respetar la naturaleza documental de Cosmos DB.

---

## **Paso 6. Configurar el formato de escritura**

En la pestaña Sink o en las propiedades de formato:

```plain text
File pattern: Set of objects
```

El patrón `Set of objects` produce un documento por línea.

---

## **Paso 7. Validar el pipeline**

116. Seleccionar **Validate**.
117. Comprobar que no aparecen errores.
118. Si aparecen advertencias, revisar:
- datasets;
- Linked Services;
- parámetros;
- rutas;
- formato JSON.
---

## **Paso 8. Ejecutar con Debug**

119. Seleccionar **Debug**.
120. Esperar a que finalice la actividad.
121. Resultado esperado:
```plain text
Status: Succeeded
```

122. Abrir la salida de la actividad Copy.
123. Revisar métricas similares a:
```plain text
Rows read: 30
Rows copied: 30
Files written: 1
```
El nombre exacto de las métricas puede variar según la versión de la interfaz.

```json
{
	"dataRead": 19311,
	"dataWritten": 12537,
	"filesWritten": 1,
	"sourcePeakConnections": 1,
	"sinkPeakConnections": 1,
	"rowsRead": 30,
	"rowsCopied": 30,
	"copyDuration": 15,
	"throughput": 4.828,
	"errors": [],
	"effectiveIntegrationRuntime": "AutoResolveIntegrationRuntime (Germany West Central)",
	"usedDataIntegrationUnits": 4,
	"billingReference": {
		"activityType": "DataMovement",
		"billableDuration": [
			{
				"meterType": "AzureIR",
				"duration": 0.06666666666666667,
				"unit": "DIUHours"
			}
		],
		"totalBillableDuration": [
			{
				"meterType": "AzureIR",
				"duration": 0.06666666666666667,
				"unit": "DIUHours"
			}
		]
	},
	"usedParallelCopies": 1,
	"executionDetails": [
		{
			"source": {
				"type": "CosmosDb"
			},
			"sink": {
				"type": "AzureBlobFS",
				"region": "Germany West Central"
			},
			"status": "Succeeded",
			"start": "7/1/2026, 9:11:52 PM",
			"duration": 15,
			"usedDataIntegrationUnits": 4,
			"usedParallelCopies": 1,
			"profile": {
				"queue": {
					"status": "Completed",
					"duration": 8
				},
				"transfer": {
					"status": "Completed",
					"duration": 5,
					"details": {
						"readingFromSource": {
							"type": "CosmosDbSqlApi",
							"workingDuration": 0,
							"timeToFirstByte": 1
						},
						"writingToSink": {
							"type": "AzureBlobFS",
							"workingDuration": 0
						}
					}
				}
			},
			"detailedDurations": {
				"queuingDuration": 8,
				"timeToFirstByte": 1,
				"transferDuration": 4
			}
		}
	],
	"dataConsistencyVerification": {
		"VerificationResult": "NotVerified"
	},
	"durationInQueue": {
		"integrationRuntimeQueue": 0
	}
}
```

---

## **Paso 9. Publicar**

Después de confirmar que funciona:

124. Seleccionar **Validate all**;
125. Seleccionar **Publish all**;
126. Confirmar con **Publish**.
# **Fase 11. Verificar el archivo en ADLS Gen2**

127. Abrir la cuenta de almacenamiento.
128. Seleccionar **Storage browser**.
129. Abrir el contenedor:
```plain text
datalake
```
130. Navegar hasta:
```plain text
raw/
└── eventos/
    └── fecha_carga=AAAA-MM-DD/
```
131. Comprobar que existe un archivo:
```plain text
eventos_AAAAMMDD_HHMMSS.json
```

132. Seleccionar **View/Edit** o descargarlo.
133. Comprobar que contiene documentos JSON.
---

## **Validación entre origen y destino**

### **Recuento en Cosmos DB**

```sql
SELECT VALUE COUNT(1)
FROM c
```

### **Validación en Data Factory**

En la salida de Copy:

```plain text
Rows read: 30
Rows copied: 30
Status: Succeeded
```

---

# **Crear un trigger programado**

Después de validar el pipeline se puede programar una carga diaria.

134. Abrir el pipeline:
```plain text
pl_cosmos_eventos_to_adls_raw
```
135. Seleccionar **Add trigger**.
136. Seleccionar **New/Edit**.
137. Crear un trigger de tipo:
```plain text
Schedule
```
138. Configurar un ejemplo:
```plain text
Name: trg_diario_eventos
Recurrence: cada 1 día
Time: 02:00
Time zone: la indicada para el curso
```

139. Seleccionar **OK**.
140. Confirmar la asociación con el pipeline.
141. Seleccionar **Publish all**.
142. Comprobarlo en:
```plain text
Manage → Triggers
```

El trigger debe aparecer en estado:

```plain text
Started
```
Gracias a la ruta dinámica, cada ejecución genera un archivo diferente:

```plain text
raw/eventos/
├── fecha_carga=2026-07-01/
│   └── eventos_20260701_020000.json
└── fecha_carga=2026-07-02/
    └── eventos_20260702_020000.json
```

---

# **Monitorización de ejecuciones automáticas**

Cuando el trigger se active, Data Factory iniciará:

```plain text
pl_cosmos_eventos_to_adls_raw
```

## **Revisar Pipeline runs**

143. Abrir Data Factory Studio.
144. Seleccionar **Monitor**.
145. Seleccionar **Pipeline runs**.
146. Abrir la pestaña **Triggered**.
147. Seleccionar **Refresh** si no aparece todavía.
148. Localizar:
```plain text
pl_cosmos_eventos_to_adls_raw
```

149. Revisar **Status**.
Estados habituales:

```plain text
Succeeded
Failed
In progress
Cancelled
```
### **Interpretación**

- `Succeeded`: el pipeline terminó correctamente.
- `Failed`: una actividad produjo un error.
- `In progress`: la ejecución sigue en curso.
- `Cancelled`: la ejecución se canceló.
---

## **Revisar el detalle de Copy**

150. Abrir la ejecución.
151. Seleccionar:
```plain text
cp_eventos_to_raw
```
152. Revisar:
```plain text
Rows read
Rows copied
Data read
Data written
Files written
Duration
Throughput
```

En una ejecución correcta:

```plain text
Rows read = Rows copied
```

Ejemplo:

```plain text
Rows read: 30
Rows copied: 30
Status: Succeeded
```

### Cómo llegar al detalle de `cp_eventos_to_raw`

1. En la barra vertical izquierda, pulsa el icono **Monitor**:
2. En Monitor, entra en:
**Pipeline runs**
3. Selecciona la pestaña o filtro **Triggered**.
- **Triggered**: ejecuciones iniciadas por un trigger programado o mediante **Trigger now**.
- **Debug**: ejecuciones realizadas con el botón **Debug**.
4. Pulsa **Refresh** y localiza tu pipeline:
```plain text
pl_cosmos_eventos_to_adls_raw
```
5. En la fila de la ejecución, pulsa:
- el nombre del pipeline, o
- en Activity Runs verás la actividad `cp_eventos_to_raw` pulsa en **Details**
6. Tambien puedes pulsar sobre el icono de **Output**. Allí podrás ver:
```plain text
Rows read
Rows copied
Data read
Data written
Files written
Duration
Throughput
```

```json
{
	"dataRead": 19311,
	"dataWritten": 12537,
	"filesWritten": 1,
	"sourcePeakConnections": 1,
	"sinkPeakConnections": 1,
	"rowsRead": 30,
	"rowsCopied": 30,
	"copyDuration": 15,
	"throughput": 6.437,
	"errors": [],
	"effectiveIntegrationRuntime": "AutoResolveIntegrationRuntime (Germany West Central)",
	"usedDataIntegrationUnits": 4,
	"billingReference": {
		"activityType": "DataMovement",
		"billableDuration": [
			{
				"meterType": "AzureIR",
				"duration": 0.06666666666666667,
				"unit": "DIUHours"
			}
		],
		"totalBillableDuration": [
			{
				"meterType": "AzureIR",
				"duration": 0.06666666666666667,
				"unit": "DIUHours"
			}
		]
	},
	"usedParallelCopies": 1,
	"executionDetails": [
		{
			"source": {
				"type": "CosmosDb"
			},
			"sink": {
				"type": "AzureBlobFS",
				"region": "Germany West Central"
			},
			"status": "Succeeded",
			"start": "7/2/2026, 2:00:14 AM",
			"duration": 15,
			"usedDataIntegrationUnits": 4,
			"usedParallelCopies": 1,
			"profile": {
				"queue": {
					"status": "Completed",
					"duration": 9
				},
				"transfer": {
					"status": "Completed",
					"duration": 4,
					"details": {
						"readingFromSource": {
							"type": "CosmosDbSqlApi",
							"workingDuration": 0,
							"timeToFirstByte": 1
						},
						"writingToSink": {
							"type": "AzureBlobFS",
							"workingDuration": 0
						}
					}
				}
			},
			"detailedDurations": {
				"queuingDuration": 9,
				"timeToFirstByte": 1,
				"transferDuration": 3
			}
		}
	],
	"dataConsistencyVerification": {
		"VerificationResult": "NotVerified"
	},
	"durationInQueue": {
		"integrationRuntimeQueue": 0
	}
}
```
La ruta sería, resumidamente:

```plain text
Monitor
└── Pipeline runs
    └── Triggered
        └── pl_cosmos_eventos_to_adls_raw
            └── cp_eventos_to_raw
                └── Details / Output
```
---

## **Revisar Trigger runs**

Abrir:

```plain text
Monitor → Trigger runs
```

Comprobar:

- nombre del trigger;
- hora de activación;
- pipeline iniciado;
- estado;
- resultado de la activación.
El trigger esperado es:

```plain text
trg_diario_eventos
```

Para que se ejecute automáticamente:

- debe estar publicado;
- debe estar en estado Started;
- debe haberse alcanzado la hora programada;
- el pipeline debe estar publicado;
- los Linked Services deben seguir siendo válidos.
# **Consideración importante sobre la zona raw**

---

# **Esquema flexible y evolución**

---

---

---

# **Diferencias con el Ejercicio 1**

---

# **Arquitectura prevista**

> **Actividad complementaria
¿Cuál es la diferencia en Linked Service y Managed Identity?
¿En que casos se aplica una o la otra? **


## Preparación reproducible del despliegue

La plantilla [despliegue-ejercicio2.json](ejercicios/EJER2/despliegue-ejercicio2.json) está preparada y ha pasado la validación previa del portal. El usuario autorizó el despliegue con los ajustes y permisos descritos. Se ha pulsado Create; finalización pendiente de verificar.

Recursos previstos: `rg-practica2`, `cosmos-practica2-dc231126`, `db-eventos/eventos` (partición `/usuario_id`, 400 RU/s y Free Tier), `stadlspractica2dc231126` y `adf-practica2-dc231126`.

Se utiliza identidad administrada para ADF en lugar de almacenar la clave de Cosmos del ejemplo original. La asignación prevista es Cosmos DB Built-in Data Reader en la cuenta nueva y Storage Blob Data Contributor solamente en su contenedor datalake. Permisos autorizados; aplicación pendiente de verificar al finalizar el despliegue.

La validación local de [eventos_web.json](ejercicios/EJER2/eventos_web.json) confirma 30 documentos, 30 IDs únicos y 10 usuarios. Resultado: [validacion-eventos-local.json](ejercicios/EJER2/validacion-eventos-local.json).

![Plantilla con trece recursos](capturas/EJER2/01-plantilla-arm.png)

![Grupo y región](capturas/EJER2/02-grupo-region.png)

![Revisión previa del despliegue](capturas/EJER2/03-revision-despliegue.png)

Referencias de la adaptación: [conector Cosmos DB](https://learn.microsoft.com/en-us/azure/data-factory/connector-azure-cosmos-db?tabs=data-factory), [plantilla de cuenta Cosmos](https://learn.microsoft.com/en-us/azure/templates/microsoft.documentdb/databaseaccounts).
