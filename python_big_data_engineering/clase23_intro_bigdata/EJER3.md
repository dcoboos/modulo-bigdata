# Ejercicio 3: **Ingesta EL de archivos históricos desde Azure Blob Storage hacia ADLS Gen2**

> **Estado: práctica pendiente de completar en Azure.** Este archivo es la guía de ejecución basada en el enunciado local; los resultados, métricas y estados Succeeded descritos son esperados o ejemplos del material, no resultados verificados de esta sesión. Las capturas del material original no se presentan como evidencias propias.
>
> Fecha de preparación: 23/11/2026. Fuente: [clase-23-introd-a-big-data.md](teoria/clase-23-introd-a-big-data.md).

## Archivos preparados y comprobados localmente

Los tres CSV se han descargado del repositorio indicado por el enunciado, conservando sus bytes UTF-8. Cada archivo tiene 60 registros, además de la cabecera. Total: 180 registros y 43 444 bytes. La transferencia mediante ADF y la igualdad de hashes entre origen y destino todavía no se han ejecutado.

| Archivo | Filas | Bytes | SHA-256 local |
| --- | ---: | ---: | --- |
| [ventas_2020.csv](ejercicios/EJER3/ventas_2020.csv) | 60 | 14412 | `452fe428ef9720615d89c4b0c460abd95a695cf9dbb52117c578fcca40afc6d7` |
| [ventas_2021.csv](ejercicios/EJER3/ventas_2021.csv) | 60 | 14477 | `ca4a61bb8838146f7f0f7235e829c9587fc9837d5236f0554845ee49ab724384` |
| [ventas_2022.csv](ejercicios/EJER3/ventas_2022.csv) | 60 | 14555 | `9e07ac4da014f4d9f302f7c5e260c59492c273a7d367205fa07b50f13d5c27c8` |

La cifra de 43 627 bytes que aparece más abajo corresponde a un ejemplo del material. Para estos archivos, el total local verificado es de 43 444 bytes.

## Evidencias de esta sesión

Ejecución en Azure y capturas de los pasos: pendientes. No se ha desplegado ni ejecutado este ejercicio.


## **1. Contexto**

## **2. Arquitectura**

## **3. Nombres recomendados**

# **Fase 1. Preparar los archivos**

> [Descarga los csv’s aqui](https://github.com/rodbalza/Master_IA-Modulo_Big_Data_26-27/tree/main/content/clases/contenido/csv/csv_clase_23).

# **Fase 2. Crear el grupo de recursos**

1. Accede a Azure Portal.
2. Busca **Resource groups** o **Grupos de recursos**.
3. Selecciona **Create**.
4. Configura:
```plain text
Resource group: rg-practica3
Region: una región permitida por la suscripción
```
5. Selecciona **Review + create**.
6. Selecciona **Create**.
Usa la misma región para todos los recursos del laboratorio.

# **Fase 3. Crear Azure Blob Storage como origen**

## **Paso 1. Crear la cuenta**

7. Busca **Storage accounts**.
8. Selecciona **Create**.
9. Configura:
```plain text
Resource group: rg-practica3
Storage account name: stblobpractica3<identificador>
Region: la misma región
Performance: Standard
Redundancy: LRS
Primary service: Azure Blob Storage
```

10. En **Advanced**, deja desactivado:
```plain text
Enable hierarchical namespace
```

La cuenta funcionará como almacenamiento de objetos estándar, no como Data Lake jerárquico.
11. Para el laboratorio, permite acceso de red público desde todas las redes.
12. Selecciona **Review + create** y después **Create**.
## **Paso 2. Crear el contenedor**

13. Abre la cuenta de almacenamiento.
14. Ve a **Data storage → Containers**.
15. Selecciona **+ Container**.
16. Configura:
```plain text
Name: historico
Public access level: Private
```

17. Selecciona **Create**.
## **Paso 3. Subir los archivos**

18. Abre el contenedor `historico`.
19. Crea o utiliza la carpeta virtual:
```plain text
ventas/
```
20. Sube:
```plain text
ventas_2020.csv
ventas_2021.csv
ventas_2022.csv
```
La estructura debe quedar:

```plain text
historico/
└── ventas/
    ├── ventas_2020.csv
    ├── ventas_2021.csv
    └── ventas_2022.csv
```

---

# **Fase 4. Crear ADLS Gen2 como destino**

## **Paso 1. Crear la cuenta**

21. Busca **Storage accounts**.
22. Selecciona **Create**.
23. Configura:
```plain text
Resource group: rg-practica3
Storage account name: stadlspractica3<identificador>
Region: la misma región
Performance: Standard
Redundancy: LRS
```

24. En **Advanced**, activa:
```plain text
Enable hierarchical namespace
```

Esta opción convierte la cuenta en ADLS Gen2 y permite trabajar con una jerarquía real de directorios.
25. Para el laboratorio, permite acceso de red público desde todas las redes.
26. Selecciona **Review + create** y después **Create**.
## **Paso 2. Crear el file system**

27. Abre la cuenta de ADLS Gen2.
28. Ve a **Data storage → Containers**.
29. Selecciona **+ Container**.
30. Crea:
```plain text
datalake
```
31. Dentro de `datalake`, crea la estructura inicial:
```plain text
raw/
└── ventas/
    └── historico/
```

ADF creará las subcarpetas de fecha y ejecución.
# **Fase 5. Crear Azure Data Factory**

32. Busca **Data factories**.
33. Selecciona **Create**.
34. Configura:
```plain text
Resource group: rg-practica3
Name: adf-practica3
Region: la misma región
Version: V2
Git configuration: Configure later
```
35. Selecciona **Review + create**.
36. Selecciona **Create**.
37. Cuando termine el despliegue, selecciona **Launch Studio**.
# **Fase 6. Autorizar la identidad administrada de ADF**

> Un **Linked Service** representa la conexión. La **Managed Identity** es el mecanismo de autenticación usado por esa conexión.

## **Paso 1. Permiso de lectura en el origen**

38. Abre la cuenta `stblobpractica3`.
39. Ve a **Access control (IAM)**.
40. Selecciona **Add → Add role assignment**.
41. Elige:
```plain text
Storage Blob Data Reader
```
42. En miembros, selecciona:
```plain text
Managed identity
```
43. Busca el tipo **Data Factory** y selecciona `adf-practica3`.
44. Confirma la asignación.
## **Paso 2. Permiso de escritura en el destino**

45. Abre `stadlspractica3`.
46. Ve a **Access control (IAM)**.
47. Añade el rol:
```plain text
Storage Blob Data Contributor
```
48. Asígnalo a la identidad administrada de la misma Data Factory.
49. Espera entre uno y cinco minutos para que se propaguen los permisos.
> Para este laboratorio, la asignación se realiza a nivel de cuenta. En producción conviene limitar el acceso al contenedor o directorio necesario y complementar con ACL de ADLS Gen2.

# **Fase 7. Crear el Linked Service del Blob Storage de origen**

En Data Factory Studio:

50. Abre **Manage**.
51. Selecciona **Linked services**.
52. Selecciona **New**.
53. Busca:
```plain text
Azure Blob Storage
```
54. Selecciona **Continue**.
55. Configura:
```plain text
Name: ls_blob_historico_practica3
Authentication type: System-assigned managed identity
Account selection method: From Azure subscription
Azure subscription: la suscripción del curso
Storage account name: stblobpractica3
```

56. Selecciona **Test connection**.
57. Debe aparecer **Connection successful**.
58. Selecciona **Create**.
# **Fase 8. Crear el Linked Service de ADLS Gen2**

59. En **Manage → Linked services**, selecciona **New**.
60. Busca:
```plain text
Azure Data Lake Storage Gen2
```
61. Selecciona **Continue**.
62. Configura:
```plain text
Name: ls_adls_practica3
Authentication type: System-assigned managed identity
Account selection method: From Azure subscription
Azure subscription: la suscripción del curso
Storage account name: stadlspractica3
```
63. Selecciona **Test connection**.
64. Selecciona **Create**.
# **Fase 9. Crear el dataset Binary de origen**

Usaremos el formato **Binary** para que ADF copie los bytes de los archivos sin analizarlos ni reescribirlos.

65. Abre **Author**.
66. En **Datasets**, selecciona **New dataset**.
67. Selecciona:
```plain text
Azure Blob Storage
```

68. Elige:
```plain text
Binary
```

69. Configura:
```plain text
Name: ds_blob_historico_ventas_bin
Linked service: ls_blob_historico_practica3
Container: historico
Directory: ventas
File: dejar vacío
```

70. Selecciona **OK**.
71. Comprueba que puedes navegar hasta los archivos. Desde el Botón Browse.
72. Ejecuta **Validate all y Publish All**
> No se importa esquema porque un dataset Binary no interpreta columnas.

# **Fase 10. Crear el dataset Binary de destino**

73. En **Author → Datasets**, selecciona **New dataset**.
74. Selecciona:
```plain text
Azure Data Lake Storage Gen2
```
75. Elige:
```plain text
Binary
```
76. Configura:
```plain text
Name: ds_adls_raw_ventas_bin
Linked service: ls_adls_practica3
File system: datalake
```
77. En la pestaña **Parameters**, crea:
```plain text
Name: pDirectorio
Type: String
Default value: raw/ventas/historico
```
78. En **Connection**, configura el directorio mediante contenido dinámico:
```plain text
@dataset().pDirectorio
```
79. Deja el nombre de archivo vacío.
80. Ejecuta **Validate all y Publish All.**
> El nombre de cada archivo se conservará desde el origen.

# **Fase 11. Crear el pipeline**

## **Paso 1. Crear el pipeline**

81. En **Author**, selecciona **Pipelines**.
82. Selecciona **New pipeline**.
83. Cambia el nombre a:
```plain text
pl_blob_historico_to_adls_raw
```
## **Paso 2. Añadir Copy data**

84. En **Activities**, busca **Copy data**.
85. Arrastra la actividad al lienzo.
86. Cambia su nombre a:
```plain text
cp_ventas_historicas_to_raw
```
## **Paso 3. Configurar Source**

87. Abre la pestaña **Source**.
88. Selecciona:
```plain text
Source dataset: ds_blob_historico_ventas_bin
```
89. En el tipo de ruta, selecciona:
```plain text
Wildcard file path
```
90. Configura:
```plain text
Wildcard folder path: vacío, porque el dataset ya apunta a ventas/
Wildcard file name: ventas_*.csv
Recursive: desactivado
Delete files after completion: desactivado
```

En algunas versiones de la interfaz puede solicitarse el directorio dentro de la configuración del wildcard. En ese caso, utiliza `ventas`.

El patrón `ventas_*.csv` seleccionará los tres archivos.

## **Paso 4. Configurar Sink**

91. Abre la pestaña **Sink**.
92. Selecciona:
```plain text
Sink dataset: ds_adls_raw_ventas_bin
```
93. Para el parámetro `pDirectorio`, selecciona **Add dynamic content**.
94. Introduce:
```plain text
@concat(
  'raw/ventas/historico/fecha_carga=',
  formatDateTime(utcNow(),'yyyy-MM-dd'),
  '/ejecucion=',
  formatDateTime(utcNow(),'yyyyMMdd_HHmmss')
)
```
95. En **Copy behavior**, selecciona:
```plain text
Preserve hierarchy
```
96. Deja desactivado el staging (Pestaña Settings).
El resultado esperado será:

```plain text
datalake/
└── raw/
    └── ventas/
        └── historico/
            └── fecha_carga=AAAA-MM-DD/
                └── ejecucion=AAAAMMDD_HHMMSS/
                    ├── ventas_2020.csv
                    ├── ventas_2021.csv
                    └── ventas_2022.csv
```
## **Paso 5. Mapping**

En una copia Binary no existe mapeo de columnas. La ausencia de Mapping confirma que no se están transformando los datos.

# **Fase 12. Validar y ejecutar en modo Debug**

97. Selecciona **Validate all**.
98. Corrige cualquier error.
99. Selecciona **Debug**.
100. Espera a que la actividad termine.
El estado esperado es:

```plain text
Succeeded
```

En la salida de una copia Binary, revisa principalmente:

```plain text
Files read: 3
Files written: 3
Data read 43627
Data written 43627
Duration
Throughput
```

```json
{
	"dataRead": 43627,
	"dataWritten": 43627,
	"filesRead": 3,
	"filesWritten": 3,
	"sourcePeakConnections": 3,
	"sinkPeakConnections": 3,
	"copyDuration": 12,
	"throughput": 14.542,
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
	"usedParallelCopies": 3,
	"executionDetails": [
		{
			"source": {
				"type": "AzureBlobStorage",
				"region": "Germany West Central"
			},
			"sink": {
				"type": "AzureBlobFS",
				"region": "Germany West Central"
			},
			"status": "Succeeded",
			"start": "7/2/2026, 7:00:57 PM",
			"duration": 12,
			"usedDataIntegrationUnits": 4,
			"usedParallelCopies": 3,
			"profile": {
				"queue": {
					"status": "Completed",
					"duration": 7
				},
				"transfer": {
					"status": "Completed",
					"duration": 3,
					"details": {
						"listingSource": {
							"type": "AzureBlobStorage",
							"workingDuration": 0
						},
						"readingFromSource": {
							"type": "AzureBlobStorage",
							"workingDuration": 0
						},
						"writingToSink": {
							"type": "AzureBlobFS",
							"workingDuration": 0
						}
					}
				}
			},
			"detailedDurations": {
				"queuingDuration": 7,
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

Una copia Binary no suele mostrar `Rows read` y `Rows copied`, porque ADF no interpreta las filas.

# **Fase 13. Publicar**

Después de una ejecución correcta:

101. Selecciona **Publish all**.
102. Revisa los cambios pendientes.
103. Confirma con **Publish**.
> La publicación guarda el pipeline, datasets y Linked Services como versión desplegada.

# **Fase 14. Verificar los archivos en ADLS Gen2**

104. Abre `stadlspractica3`.
105. Selecciona **Storage browser**.
106. Abre:
```plain text
datalake/
raw/
ventas/
historico/
fecha_carga=AAAA-MM-DD/
ejecucion=AAAAMMDD_HHMMSS/
```

107. Comprueba que existen:
```plain text
ventas_2020.csv
ventas_2021.csv
ventas_2022.csv
```

108. Descarga o abre uno de los archivos.
109. Verifica:
- la cabecera se conserva;
- el archivo contiene 60 registros de datos;
- las fechas corresponden al año del archivo;
- no se han añadido ni eliminado columnas;
- los nombres de archivo no han cambiado.
# **Fase 15. Ejecutar como carga histórica**

Esta práctica representa una carga histórica puntual. La opción recomendada es:

110. Abrir el pipeline publicado.
111. Seleccionar **Add trigger**.
112. Seleccionar **Trigger now**.
113. Confirmar la ejecución.
> No es necesario crear un trigger diario para tres archivos estáticos. Si en el futuro llegan nuevos archivos históricos, se puede añadir:
- un trigger programado;
- un trigger basado en eventos de Blob Storage;
- un proceso de archivo o cuarentena;
- una tabla de control de archivos ya procesados.

# **Fase 16. Monitorización**

114. En Data Factory Studio, abre **Monitor**.
115. Entra en **Pipeline runs**.
116. Recuerda:
- Debug: ejecuciones realizadas con Debug
- Triggered: ejecuciones realizadas con Trigger now o un trigger
117. Localiza:
```plain text
pl_blob_historico_to_adls_raw
```
118. Abre la actividad:
```plain text
cp_ventas_historicas_to_raw
```
119. Revisa:
```plain text
Status
Files read
Files written
Data read
Data written
Duration
Throughput
```

Pulsando en Details:

120. El resultado esperado es (Pulsar en Output):
```json
{
	"dataRead": 43627,
	"dataWritten": 43627,
	"filesRead": 3,
	"filesWritten": 3,
	"sourcePeakConnections": 3,
	"sinkPeakConnections": 3,
	"copyDuration": 15,
	"throughput": 10.907,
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
	"usedParallelCopies": 3,
	"executionDetails": [
		{
			"source": {
				"type": "AzureBlobStorage",
				"region": "Germany West Central"
			},
			"sink": {
				"type": "AzureBlobFS",
				"region": "Germany West Central"
			},
			"status": "Succeeded",
			"start": "7/2/2026, 7:09:25 PM",
			"duration": 15,
			"usedDataIntegrationUnits": 4,
			"usedParallelCopies": 3,
			"profile": {
				"queue": {
					"status": "Completed",
					"duration": 9
				},
				"transfer": {
					"status": "Completed",
					"duration": 4,
					"details": {
						"listingSource": {
							"type": "AzureBlobStorage",
							"workingDuration": 0
						},
						"readingFromSource": {
							"type": "AzureBlobStorage",
							"workingDuration": 0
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


## Plantilla preparada

La configuración reproducible está en [despliegue-ejercicio3.json](ejercicios/EJER3/despliegue-ejercicio3.json). Todavía no se ha cargado, validado ni desplegado en Azure.
