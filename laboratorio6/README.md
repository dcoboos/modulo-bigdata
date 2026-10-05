## LABORATORIO 6

### Paso 1. Aprovisionar una base de datos Azure SQL
Primero, cree una base de datos Azure SQL con datos de ejemplo.

![Crear Servicio](images/crearserviciodatabase.png)

### Paso 2. Crear la carga de trabajo de prueba

La base de datos de ejemplo AdventureWorksLT contiene datos de productos y clientes, pero sus tablas son pequeñas. Necesitas una tabla más grande para generar planes de ejecución y estadísticas de consulta útiles. En esta sección, crearás una OrderHistorytabla con 80 000 filas que simula un año de datos de pedidos.

1. #### Conéctese a su base de datos Azure SQL mediante SSMS.
![SSMS](images/entrarssm.png)

2. Ejecute el siguiente script para crear y rellenar la OrderHistorytabla:
![Script1](images/primerscript.png)
3. Verifique que la tabla se haya creado y rellenado correctamente:
![Consulta1](images/consulta1.png)

### Paso 3. Habilitar y configurar Query Store

Query Store captura el texto de las consultas, los planes de ejecución y las estadísticas de tiempo de ejecución directamente en la base de datos. Habilítelo con la configuración recomendada antes de comenzar a ejecutar consultas para que capture toda la información a partir de ese momento.

1. Ejecute el siguiente script para habilitar Query Store y borrar cualquier dato anterior:
![Script2](images/script2.png)
2. Verifique que Query Store esté activo:
![Consulta2](images/consulta2.png)

### Paso 4. Analizar los planes de ejecución y añadir un índice faltante.

Los planes de ejecución muestran los operadores exactos, los métodos de acceso a datos y las estimaciones de costos que el optimizador seleccionó para una consulta. En esta sección, ejecutará una consulta con un rendimiento deficiente, analizará el plan para comprender el motivo y lo solucionará con un índice de cobertura.

1. En SSMS, seleccione Incluir plan de ejecución real (Ctrl+M) para habilitar la captura del plan.
2. Ejecute la siguiente consulta que utiliza el equipo de atención al cliente para buscar los pedidos recientes de un cliente:
![Script3](images/script3.png)

3. Seleccione la pestaña Plan de ejecución y examine el plan. Busque lo siguiente:

Escaneo de índice agrupado en OrderHistory. El motor lee cada fila porque no hay índice en CustomerIDo OrderDate.
Número estimado frente al número real de filas en el operador de escaneo. Pase el cursor sobre el operador de escaneo y compare estos valores. Una gran diferencia indica estadísticas desactualizadas.
Si aparece una sugerencia de índice faltante en texto verde en la parte superior del plan, este mensaje significa que el optimizador cree que un índice podría ayudar a esta consulta.
![Plan ejecucion](images/planejecucion.png)

![Indice plan ejecucion](images/indiceplandejecucion.png)

4. Vaya a la pestaña Mensajes y observe el logical readsvalor de OrderHistory. Este valor es el número de páginas de 8 KB que el motor leyó para ejecutar la consulta.

![Mensajes](images/mensajes.png)

5. Cree el índice de cobertura. En lugar de utilizar la sugerencia exacta del plan, añada una DESCordenación OrderDatepara que el motor lea primero las órdenes más recientes sin una ordenación adicional:

![Script4](images/script4.png)

6. Vuelva a ejecutar la misma consulta. En el plan de ejecución, ahora debería ver una búsqueda de índice activada IX_OrderHistory_CustomerDateen lugar de un escaneo de índice agrupado. En la pestaña Mensajes , compare el nuevo logical readsvalor con el anterior.

![Plan 2](images/planejecucion2.png)

### Paso 5. Utilice los DMV para encontrar las consultas más costosas.

Los planes de ejecución analizan una consulta a la vez. Las vistas de administración dinámica (DMV) ofrecen una visión más amplia de todas las consultas en la base de datos, lo que ayuda a encontrar las más costosas antes de analizar los planes individuales.

1. Ejecute la siguiente consulta para encontrar las cinco consultas con mayor tiempo promedio de CPU:

![Consulta 3](images/consulta3.png)

2. El índice existente IX_OrderHistory_CustomerDatecubre las consultas que filtran por CustomerID, pero el equipo de almacén también ejecuta un informe que filtra por Statusy se une a la Producttabla. Ejecute esta consulta varias veces para que el optimizador registre el índice faltante:

![Consulta 4](images/consulta4.png)

3. Ahora consulta las DMV de índice faltantes para ver qué recomienda el optimizador para toda la carga de trabajo:

![Consulta 5](images/consulta5.png)

### Paso 5. Simule y detecte una regresión de plan con Query Store.

1. Borre el almacén de consultas y reconfigúrelo para que se registre cada llamada a procedimiento almacenado:
![Script 5](images/script5.png)
2. Reemplazar el índice de cobertura por uno que no lo sea. Sin columnas INCLUDE, el optimizador debe decidir entre una búsqueda de índice con búsquedas de clave (rápida para pocas filas) y un escaneo completo de la tabla (más económico cuando hay muchas búsquedas de clave). Esta decisión es lo que hace posible la detección de parámetros:
![script6](images/script6.png)
![script7](images/script7.png)
3. Se añaden datos sesgados para que un cliente tenga muchos más pedidos que los demás. Estos datos sesgados crean las condiciones para la manipulación de parámetros, ya que le dan al optimizador un motivo para elegir planes diferentes para clientes diferentes:
![script8](images/script8.png)
4. Actualizar las estadísticas para que el optimizador conozca la nueva distribución de datos:
![script9](images/script9.png)
5. Cree un procedimiento almacenado que encapsule la consulta del pedido del cliente. Los procedimientos almacenados almacenan en caché sus planes de ejecución, lo que provoca que se produzca la detección de parámetros:
![script10](images/script10.png)

### Provoca la regresión 
1. Borre la caché del procedimiento y compile el plan rápido ejecutando el procedimiento con CustomerID 29485 (menos de 100 filas). El optimizador compila un plan con una búsqueda de índice :
![script11](images/script11.png)
2. Ahora borre la caché y compile el plan lento llamando con CustomerID 1 (más de 50 000 filas). El optimizador compila un escaneo de índice agrupado porque escanear toda la tabla es más económico que realizar 50 000 búsquedas de claves:
![script12](images/script12.png)
3. Vuelva a ejecutar el procedimiento con el ID de cliente 29485. El optimizador reutiliza el plan de escaneo almacenado en caché, aunque el plan de búsqueda fue más rápido para este cliente:
![script13](images/script13.png)
4. Guarda los datos de Query Store en el disco para que la interfaz gráfica de usuario pueda mostrar los resultados inmediatamente:
![script14](images/script14.png)

### Verificar la imposición del plan con T-SQL
![script15](images/script15.png)

2. Pruebe el plan forzado ejecutando el procedimiento nuevamente. El optimizador utiliza el plan de búsqueda forzada independientemente del valor del parámetro:
![script16](images/script16.png)
3. Para confirmar que el plan de búsqueda también se utiliza allí, ahora ejecutemos el procedimiento con el otro valor del parámetro:
![script17](images/script17.png)
4. Restaure el índice de cobertura y limpie el procedimiento almacenado para los ejercicios restantes:
![script18](images/script18.png)

### Paso 6. Aplicar una sugerencia de Query Store

1. En SSMS, seleccione Incluir plan de ejecución real (Ctrl+M) si aún no está habilitado y ejecute la siguiente consulta. Esta consulta agrupa los pedidos por cliente, producto, categoría y estado, y luego aplica varias funciones de ventana con diferentes particiones. Cada partición requiere una ordenación independiente, lo que aumenta el costo de la consulta.
![script19](images/script19.png)
2. Encuentra la respuesta query_ida esta consulta en Query Store:
![script20](images/script20.png)
3. Elimina la pista cuando hayas terminado las pruebas:


### Paso 7. Identificar y resolver bloqueos

En Azure SQL Database, el aislamiento de instantáneas confirmadas de lectura (RCSI) está habilitado de forma predeterminada, por lo que las operaciones de lectura no bloquean las de escritura. Sin embargo, dos operaciones de escritura dirigidas a la misma fila aún se bloquean entre sí. En esta sección, simulará un escenario de bloqueo reportado por el equipo de almacenamiento y utilizará vistas de administración dinámica (DMV) para diagnosticarlo.ç

1. Abra tres ventanas de consulta separadas en SSMS, todas conectadas a la misma base de datos. Denomínelas mentalmente Ventana 1, Ventana 2 y Ventana 3.

2. En la ventana 1 , inicie una transacción que actualice el estado de un pedido pero no se confirme. Esta consulta simula una aplicación de almacén que falló a mitad de la transacción:
![SCRIPT21](images/scrip21.png)
3. En la ventana 3 , identifique la cadena de bloqueo e investigue qué está haciendo el bloqueador principal:
![Script22](images/script22.png)

4. En la ventana 1 , resuelva el bloqueo revirtiendo la transacción:
![Script23](images/script23.png)