# LABORATORIO 3

## Paso 1. Importar el cuaderno de laboratorio

En el espacio de trabajo de Databricks, selecciona Espacio de trabajo en la barra lateral izquierda.
Navega o crea la carpeta donde quieres guardar tus cuadernos de laboratorio (por ejemplo, tu carpeta de inicio).
Selecciona el menú ⋮ (kebab) o haz clic derecho en la carpeta, luego selecciona Importar.
Selecciona URL, introduce la siguiente URL y selecciona Importar: https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/03-create-and-organize-objects-in-unity-catalog.ipynb
Abre el cuaderno importado. En el selector de cómputo en la parte superior del cuaderno, elige Computación sin servidor.

![1](images/1.png)


## Paso 2. Trabaja con el cuaderno
Abre el cuaderno importado y sigue las instrucciones de cada celda para completar los Ejercicios 1–6. Cuando llegues a la celda de Siguientes pasos al final del cuaderno, vuelve aquí y continúa con el ejercicio que aparece a continuación.

![2](images/2.png)

### Ejercicio: Configurar un espacio Genie de IA/BI (opcional)
Esta tarea opcional requiere un Espacio Genie, que se configura completamente a través de la interfaz de Databricks — no en un cuaderno.

Tras completar los ejercicios del cuaderno, puedes crear opcionalmente un Genie Space para experimentar consultas en lenguaje natural sobre tus datos de la Universidad Lakeside.

En la barra lateral izquierda, selecciona + Nuevo > espacio Genie.
En Data, añade las siguientes tablas:
edu_dev.silver.students
edu_dev.silver.courses
edu_dev.silver.enrollments
edu_dev.silver.vw_student_enrollments
edu_dev.gold.vw_department_enrollment_stats
Nombra el espacio .Lakeside University Analytics
Para la columna, actualiza la descripción a: enrollments.gradeNumerical grade on a 0.0–10.0 scale where 8.5+ is an A, 7.0+ is a B, 5.5+ is a C, 4.0+ is a D, and below 4.0 is an F.
Ve a la pestaña de Chat y pregunta: "¿Qué departamento tiene la nota media más alta?"
Revisa el SQL generado por Genie y compáralo con tu vista vw_department_enrollment_stats materializada.