# LABORATORIO 4

### Paso 1. Antes de abrir el cuaderno: crea un grupo de Databricks.

En el ejercicio 1, otorgarás permisos a un grupo de Databricks. Crea el grupo ahora para que esté listo cuando llegues a ese ejercicio.

En el espacio de trabajo de Databricks, seleccione su nombre de usuario (arriba a la derecha) → Configuración .
Navegue a Identidad y acceso → Grupos → seleccione Administrar → Agregar grupo .
Asigne un nombre al grupo retail-analystsy seleccione Guardar .
Una vez creado el grupo, añade tu cuenta de usuario como miembro.

![1](images/1.png)

## Paso 2. Antes del ejercicio 4: Crear un Azure Key Vault

El ejercicio 4 requiere un Azure Key Vault con un secreto creado previamente. Complete estos pasos en el portal de Azure antes de llegar al ejercicio 4 del cuaderno, o prepárelos en paralelo.

### Paso 1: Crear el almacén de claves
Abra el portal de Azure y seleccione Crear un recurso .
Busque Key Vault y seleccione Crear .
Configurar Key Vault:
Grupo de recursos : utilice su grupo de recursos de laboratorio.
Nombre del almacén de claves : kv-northmart-<your-initials>(debe ser único a nivel global).
Región : la misma región que tu espacio de trabajo de Databricks.
Nivel de precios : Estándar.
En la pestaña Configuración de acceso , establezca el modelo de permisos en Política de acceso a la bóveda .
Seleccione Revisar + crear y luego Crear .

![2](images/2.png)

### Paso 2: Agregue una política de acceso para su usuario.
Una vez desplegado Key Vault, ábralo en el portal.
Seleccione Políticas de acceso → Crear .
En Permisos secretos , seleccione Obtener y listar .
En la sección Principal , busque y seleccione su cuenta de usuario de Azure.
Seleccione Crear para guardar la política.

![3](images/3.png)

### Paso 3: Añade un secreto
En Key Vault, seleccione Secretos → Generar/Importar .
Configure lo siguiente:
Nombre :loyalty-api-key
Valor :NORTHMART-LOYALTY-2026-SECURE
Seleccione Crear .

![4](images/4.png)

### Paso 4: Anote los detalles de la bóveda de llaves.
Antes de salir de Key Vault, vaya a Propiedades y copie:

URI de la bóveda (nombre DNS), por ejemplo: https://kv-northmart-abc.vault.azure.net/
ID del recurso , por ejemplo: /subscriptions/xxxxxxxx/resourceGroups/rg-lab/providers/Microsoft.KeyVault/vaults/kv-northmart-abc
Necesitarás ambos valores al crear el ámbito secreto de Databricks en el Ejercicio 4.
![5](images/5.png)

### Paso 5: Crear un ámbito secreto de Databricks
En tu navegador, ve a:

código
 https://<your-databricks-workspace-url>#secrets/createScope
⚠️ La S en createScope debe estar en mayúscula. Reemplácela <your-databricks-workspace-url>con la URL real de su espacio de trabajo (omita cualquier barra diagonal final).

Configurar el ámbito:
Nombre del ámbito :retail-kv-scope
Director de gestión :All workspace users
Nombre DNS : pegue la URI de la bóveda del paso 4.
ID del recurso : pegue el ID del recurso del paso 4.
Seleccione Crear .

![6](images/6.png)
