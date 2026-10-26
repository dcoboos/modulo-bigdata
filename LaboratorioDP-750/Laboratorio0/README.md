## LABORATORIO 0

# LABORATORIO 0 — Configuración de Azure Databricks

## Objetivo

Preparar el entorno de Azure Databricks mediante Azure Cloud Shell, ejecutar el script de aprovisionamiento y acceder al espacio de trabajo que se utilizará durante los laboratorios del curso DP-750.

---

## Tarea 1. Abrir Azure Cloud Shell

1. Iniciar sesión en el [Portal de Azure](https://portal.azure.com) utilizando las credenciales proporcionadas.
2. Seleccionar el botón **Cloud Shell (`>_`)** en la barra de herramientas superior del portal.
3. Si se solicita, seleccionar **Bash** como tipo de shell.

> **Nota:** Si el botón de Cloud Shell no está visible, puede deberse al tamaño de la ventana del navegador. Se puede ampliar la ventana o acceder directamente desde [Azure Cloud Shell](https://shell.azure.com).



### Configuración inicial

Si es la primera vez que se utiliza Cloud Shell:

1. Seleccionar **No se requiere cuenta de almacenamiento**.
2. Elegir la suscripción de Azure correspondiente.
3. Pulsar **Aplicar**.
4. Esperar a que aparezca el terminal de Cloud Shell.

El terminal debería mostrar un indicador similar a este:

```bash
yourname@Azure:~$
```
![1](images/1.png)
---

## Tarea 2. Ejecutar el script de aprovisionamiento

Desde Azure Cloud Shell, ejecutar el siguiente comando para descargar y ejecutar el script de configuración del entorno:

```bash
curl -sL https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Instructions/Labs/00-setup.sh | bash
```

Este comando realiza dos operaciones:

- `curl -sL`: descarga el contenido del script desde el repositorio oficial de Microsoft Learning.
- `| bash`: ejecuta el script descargado utilizando Bash.

### Aprovisionamiento de recursos

Esperar a que finalice el despliegue de los recursos en Azure.

**Tiempo estimado:** aproximadamente 5 minutos.

> **Nota:** La región de Azure se selecciona aleatoriamente entre las regiones públicas compatibles. Los nombres del espacio de trabajo y del grupo de recursos son fijos para facilitar su identificación en los siguientes laboratorios.

![2](images/2.png)
---

## Tarea 3. Abrir el espacio de trabajo de Azure Databricks

Una vez finalizado el aprovisionamiento:

1. Acceder al [Portal de Azure](https://portal.azure.com).
2. Buscar **Azure Databricks** en la barra de búsqueda superior.
3. Seleccionar el servicio **Azure Databricks**.
4. Localizar y seleccionar el espacio de trabajo **`adb-dp750`**.
5. En la página de información general, seleccionar **Iniciar espacio de trabajo**.
6. Esperar a que se abra la interfaz de Azure Databricks en una nueva pestaña.

### Verificación

Comprobar que se puede acceder correctamente a la página principal de Azure Databricks.

Si la interfaz se muestra correctamente, el entorno está preparado para comenzar los laboratorios del curso.

![3](images/3.png)
---

## Recursos creados

| Recurso | Nombre |
|---|---|
| Espacio de trabajo de Azure Databricks | `adb-dp750` |
| Grupo de recursos | `rg-dp750` |
| Región | Seleccionada automáticamente |
| Suscripción | Suscripción de Azure utilizada |

> **Importante:** Guardar el nombre del grupo de recursos `rg-dp750`. Será necesario para localizar y eliminar los recursos cuando finalicen los laboratorios y evitar costes innecesarios.

---

## Resultado del laboratorio

Al finalizar este laboratorio se habrá conseguido:

- Acceder a Azure Cloud Shell utilizando Bash.
- Ejecutar el script de aprovisionamiento de Microsoft Learning.
- Preparar los recursos necesarios en Azure.
- Acceder al espacio de trabajo de Azure Databricks.
- Verificar que el entorno está disponible para realizar los siguientes laboratorios.

**Estado:** Entorno preparado para comenzar los laboratorios de Azure Databricks DP-750, una vez completadas las verificaciones.