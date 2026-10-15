## LABORATORIO 9

## Paso 1. Aprovisionar una base de datos SQL de Azure

Primero, cree una base de datos Azure SQL con datos de muestra.

## Paso 2. Cree un proyecto Foundry e implemente modelos Azure OpenAI
A continuación, cree un proyecto en Microsoft Foundry e implemente un modelo de chat y un modelo de incrustación.

Crea un proyecto de fundición
El primer paso es crear un nuevo proyecto en Microsoft Foundry, que servirá como espacio de trabajo para implementar y administrar sus modelos Azure OpenAI.

Vaya a Microsoft Foundry e inicie sesión con su cuenta de Azure.

![1](images/1.png)

Crea un nuevo proyecto:

Si se muestra el nombre de un proyecto en la esquina superior izquierda, selecciónelo y luego seleccione Crear nuevo proyecto. Si no existe ningún proyecto, seleccione + Crear proyecto desde la página de inicio.
Ingrese el nombre de un proyecto (por ejemplo, proj-sqlailab).
Ampliar opciones avanzadas. Seleccione el mismo grupo de suscripciones y recursos que utilizó para su base de datos Azure SQL y elija una región donde estén disponibles los modelos Azure OpenAI.
Seleccione Crear. Si aparece un mensaje que dice Vamos, seleccione Vamos.
Implementar modelos OpenAI de Azure
Implementarás dos modelos: gpt-5.4-mini (para completar el chat) y text-embedding-3-small (para incrustaciones). Los siguientes pasos lo guiarán en la implementación de ambos modelos.

![2](images/2.png)


Ahora implemente el modelo de incrustación. Seleccione Descubrir en la navegación superior y busque text-embedding-3-small. Selecciónelo de los resultados de búsqueda.
En la página de detalles del modelo, seleccione el menú desplegable Implementar y elija Configuración predeterminada.
Si aparece un cuadro de diálogo Seleccionar un proyecto para implementar, seleccione la misma región y proyecto que antes y seleccione Continuar.
Una vez completada la implementación, el modelo ahora está implementado.
![3](images/3.png)
Seleccione Construir > Modelos en la navegación superior para verificar que aparezcan ambas implementaciones.
Recuperar el punto final de Azure OpenAI
Ahora recupere el punto final de Azure OpenAI que necesita para los pasos de T-SQL más adelante.

En el portal de Azure, navegue hasta su grupo de recursos y seleccione el recurso Foundry que se creó con su proyecto (por ejemplo, proj-sqlailab-resource).
En el menú de la izquierda, seleccione Gestión de recursos > Claves y punto final. Seleccione la pestaña OpenAI y anote la URL del punto final (por ejemplo, ). Necesitará el nombre del punto final (la parte anterior) más adelante.https://proj-sqlailab-resource.openai.azure.com/.openai.azure.com

![4](images/4.png)

## Paso 3. Configurar el acceso de identidad administrada

Dado que Azure SQL Database utiliza una identidad administrada asignada por el sistema para autenticarse con Azure OpenAI, debe habilitar dicha identidad en su servidor SQL y otorgarle acceso al recurso de Azure OpenAI. Este método es más seguro que el uso de claves de API y no requiere almacenar información confidencial.


En el portal de Azure, navegue hasta el servidor SQL que creó anteriormente (el servidor lógico, no la base de datos).
En el menú de la izquierda, seleccione Seguridad > Identidad .
En Identidad administrada asignada por el sistema , establezca el Estado en Activado y seleccione Guardar .
![5](images/5.png)
Una vez que la identidad administrada esté habilitada en su SQL Server, navegue hasta su recurso de Azure OpenAI (por ejemplo, adventureworks-openai ).
En el menú de la izquierda, seleccione Control de acceso (IAM) .
Seleccione + Agregar y luego seleccione Agregar asignación de rol .
En la pestaña Rol , busque y seleccione Usuario de OpenAI de Cognitive Services y, a continuación, seleccione Siguiente .
En la pestaña Miembros , seleccione Identidad administrada y, a continuación, seleccione + Seleccionar miembros .
En el panel Seleccionar identidades administradas , establezca Identidad administrada en Servidor SQL , seleccione su servidor SQL de la lista y, a continuación, seleccione Seleccionar .
Seleccione Revisar + asignar dos veces para completar la asignación de roles.

![6](images/6.png)

## Paso 4. Crear la tabla ProductReview

La base de datos de ejemplo AdventureWorksLT contiene información de productos, pero no reseñas de clientes. En este paso, descargará y ejecutará un script que crea una tabla ProductReview con 140 reseñas realistas de diversas categorías de productos. Estas reseñas proporcionan los datos de texto para los que generará las incrustaciones en este ejercicio.

Descarga el script de revisión desde product-reviews-insert.sql y guárdalo localmente.
Abra el archivo descargado y ejecute el script completo en su base de datos AdventureWorksLT .
Verifique que la tabla se haya creado y rellenado ejecutando:

SQL
 SELECT COUNT(*) AS TotalReviews FROM dbo.ProductReview;
 GO

![7](images/7.png)

## Paso 5. Cree una credencial con ámbito de base de datos y un modelo externo para incrustaciones.

Configure las credenciales y la referencia del modelo necesarias para llamar a Azure OpenAI desde T-SQL. Cree una única credencial utilizando la identidad administrada asignada por el sistema de su servidor Azure SQL. Esta credencial se utiliza tanto CREATE EXTERNAL MODELpara las incrustaciones como sp_invoke_external_rest_endpointpara las funciones de autocompletado de chat, y elimina la necesidad de claves de API.


Para crear una credencial con ámbito de base de datos mediante identidad administrada, abra una nueva ventana de consulta y ejecute el siguiente script. Reemplace <your-openai-endpoint>con el nombre del punto final que anotó en la pestaña OpenAI (por ejemplo, si su punto final es https://proj-sqlailab-resource.openai.azure.com/, use proj-sqlailab-resource ).

SQL
 -- Create a database master key if one doesn't exist
 IF NOT EXISTS (SELECT * FROM sys.symmetric_keys WHERE name = '##MS_DatabaseMasterKey##')
     CREATE MASTER KEY ENCRYPTION BY PASSWORD = '<your strong password here>';
 GO

 -- Create a credential using Managed Identity
 CREATE DATABASE SCOPED CREDENTIAL [https://<your-openai-endpoint>.openai.azure.com]
 WITH IDENTITY = 'Managed Identity', SECRET = '{"resourceid":"https://cognitiveservices.azure.com"}';
 GO
📝 Reemplazar <your strong password here>con una contraseña segura. Reemplazar <your-openai-endpoint>con el nombre del punto final de la pestaña OpenAI (por ejemplo, proj-sqlailab-resource ).

⚠ Importante : No modifique el resourceidvalor en SECRET. Debe permanecer exactamente igual https://cognitiveservices.azure.com. Esta es la audiencia fija de OAuth para Azure Cognitive Services, no la URL específica de su punto final. Modificarla provocará errores de autenticación.

![8](images/8.png)

Ahora crea una referencia de modelo externa para el modelo de incrustación. Esta referencia te permite usarla AI_GENERATE_EMBEDDINGSdirectamente en T-SQL. Reemplaza <your-openai-endpoint>con el nombre de tu punto final.

SQL
 -- Create an external model reference for embeddings
 CREATE EXTERNAL MODEL my_embedding_model
 WITH (
     LOCATION = 'https://<your-openai-endpoint>.openai.azure.com/openai/deployments/text-embedding-3-small/embeddings?api-version=2024-10-21',
     API_FORMAT = 'Azure OpenAI',
     MODEL_TYPE = EMBEDDINGS,
     MODEL = 'text-embedding-3-small',
     CREDENTIAL = [https://<your-openai-endpoint>.openai.azure.com]
 );
 GO
📝 Reemplace <your-openai-endpoint>con el mismo nombre de punto final que utilizó en la credencial. El api-versionvalor 2024-10-21es la versión GA actual de la API REST de Azure OpenAI. Esta MODELopción es obligatoria y debe coincidir con el nombre del modelo.

![9](images/9.png)

## Paso 6. Agregue una columna vectorial y genere incrustaciones.

En esta sección, se agrega una columna vectorial a la tabla ProductReview y se generan incrustaciones para el texto de la reseña. El modelo de incrustación convierte el texto de cada reseña en un vector de 1536 dimensiones que captura su significado semántico.

Para almacenar las incrustaciones de las reseñas, agregue una columna vectorial a la dbo.ProductReviewtabla:

SQL
 -- Add a vector column to store review text embeddings
 ALTER TABLE dbo.ProductReview
 ADD ReviewVector VECTOR(1536);
 GO

📝 Este VECTOR(1536)tipo de datos almacena un vector de 1536 dimensiones, que coincide con la salida del modelo text-embedding-3-small . Cada elemento se almacena como un número de coma flotante de precisión simple (4 bytes), por lo que un vector de 1536 dimensiones utiliza aproximadamente 6 KB por fila.

Primero, prueba la generación de incrustaciones en una sola reseña. Esta prueba confirma que el modelo externo y las credenciales funcionan correctamente:

SQL
 -- Test embedding generation on a single review
SELECT TOP 1
    r.ReviewID,
    r.ReviewTitle,
    AI_GENERATE_EMBEDDINGS(
        r.ReviewTitle + ': ' + r.ReviewText
        USE MODEL my_embedding_api
    ) AS TestEmbedding
FROM dbo.ProductReview AS r;
GO
📝 Deberías ver una larga secuencia de números decimales. Esto confirma que tus credenciales, el modelo externo y la implementación de Azure OpenAI están configurados correctamente. Si aparece un error, comprueba que la asignación del rol de identidad administrada se haya aplicado (puede tardar hasta 5 minutos).

![10](images/10.png)

Ahora genera incrustaciones para todas las reseñas en lotes. El script combina el nombre del producto, el título de la reseña y el texto de la reseña para crear incrustaciones más completas, y procesa 30 reseñas por lote con lógica de reintento para límites de tasa:

SQL
-- Generate embeddings in batches to avoid API rate limits

DECLARE @batchSize INT = 30;
DECLARE @rowsUpdated INT = 1;
DECLARE @retryCount INT;
DECLARE @maxRetries INT = 3;

WHILE @rowsUpdated > 0
BEGIN
    SET @retryCount = 0;

    RETRY:
    BEGIN TRY

        UPDATE TOP (@batchSize) r
        SET r.ReviewVector = AI_GENERATE_EMBEDDINGS(
            p.Name + ' - ' + r.ReviewTitle + ': ' + r.ReviewText
            USE MODEL my_embedding_api
        )
        FROM dbo.ProductReview r
        INNER JOIN SalesLT.Product p
            ON r.ProductID = p.ProductID
        WHERE r.ReviewVector IS NULL;

        SET @rowsUpdated = @@ROWCOUNT;

        -- Esperar 2 segundos entre lotes
        IF @rowsUpdated > 0
            WAITFOR DELAY '00:00:02';

    END TRY

    BEGIN CATCH

        SET @retryCount += 1;

        IF @retryCount <= @maxRetries
        BEGIN
            PRINT 'Reintentando en 5 segundos... Intento '
                + CAST(@retryCount AS NVARCHAR(10));

            WAITFOR DELAY '00:00:05';

            GOTO RETRY;
        END
        ELSE
            THROW;

    END CATCH
END;
GO

![11](images/11.png)

## Paso 7. Verificar e inspeccionar las incrustaciones generadas.

Tras generar las incrustaciones, verifique que todas las reseñas tengan vectores e inspeccione las propiedades de los vectores.

Comprueba cuántas reseñas tienen contenido incrustado:

SQL
 -- Verify embedding counts
 SELECT 
     COUNT(*) AS TotalReviews,
     COUNT(ReviewVector) AS ReviewsWithEmbeddings,
     COUNT(*) - COUNT(ReviewVector) AS ReviewsMissingEmbeddings
 FROM dbo.ProductReview;
 GO
📝 Todas las 140 reseñas deberían tener incrustaciones. Si falta alguna, ejecute de nuevo el script de incrustación por lotes, ya que solo procesa las filas donde ReviewVector IS NULL.

![12](images/12.png)

Inspeccione las dimensiones del vector y el tipo de datos utilizando VECTORPROPERTY:

SQL
 -- Check vector metadata
 SELECT TOP 1
     r.ReviewID,
     r.ReviewTitle,
     VECTORPROPERTY(r.ReviewVector, 'Dimensions') AS VectorDimensions,
     VECTORPROPERTY(r.ReviewVector, 'BaseType') AS VectorBaseType,
     DATALENGTH(r.ReviewVector) AS VectorSizeBytes
 FROM dbo.ProductReview r
 WHERE r.ReviewVector IS NOT NULL;
 GO

📝 VECTORPROPERTYDevuelve metadatos sobre un vector. Deberías ver 1536 dimensiones, un floattipo base y aproximadamente 6148 bytes por vector. Esta función es útil para validar que los vectores tengan la estructura esperada, especialmente al solucionar errores de discrepancia de dimensiones.

![13](images/13.png)
Vea una muestra de valores vectoriales reales para su revisión:

SQL
 -- View a sample embedding
 SELECT TOP 1
     r.ReviewID,
     r.ReviewTitle,
     LEFT(CAST(r.ReviewVector AS NVARCHAR(MAX)), 200) AS EmbeddingPreview
 FROM dbo.ProductReview r
 WHERE r.ReviewVector IS NOT NULL;
 GO

![14](images/14.png)

## Paso 8. Validar las incrustaciones con una búsqueda vectorial básica

Para confirmar que las incrustaciones capturan el significado semántico, ejecute una búsqueda básica de similitud vectorial utilizando VECTOR_DISTANCE. Esta función calcula la distancia coseno entre dos vectores, donde valores más pequeños indican mayor similitud.

Buscar reseñas similares a una pregunta en lenguaje natural:

SQL
 -- Find reviews semantically similar to a question
 DECLARE @searchText NVARCHAR(1000) = 'Which tires last the longest and resist punctures?';
 DECLARE @searchVector VECTOR(1536);

 -- Generate an embedding for the search text
 SELECT @searchVector = AI_GENERATE_EMBEDDINGS(@searchText USE MODEL my_embedding_model);

 -- Find the 5 closest reviews by cosine distance
 SELECT TOP 5
     p.Name AS ProductName,
     r.ReviewTitle,
     r.ReviewText,
     r.Rating,
     VECTOR_DISTANCE('cosine', @searchVector, r.ReviewVector) AS Distance
 FROM dbo.ProductReview r
 INNER JOIN SalesLT.Product p ON r.ProductID = p.ProductID
 ORDER BY Distance;
 GO

![15](images/15.png)
📝 Los resultados deberían mostrar reseñas relacionadas con neumáticos que aborden la resistencia a los pinchazos y la durabilidad, aunque el texto de búsqueda y el de la reseña utilicen una redacción diferente. Esto confirma que las incrustaciones capturan el significado semántico. VECTOR_DISTANCELa métrica del coseno devuelve valores entre 0 (idéntico) y 2 (opuesto). Los valores más bajos indican que la reseña es más relevante para la pregunta.

Compare la búsqueda semántica con una simple búsqueda por palabras clave:

SQL
 -- Keyword search for comparison
 SELECT TOP 5
     p.Name AS ProductName,
     r.ReviewTitle,
     r.ReviewText,
     r.Rating
 FROM dbo.ProductReview r
 INNER JOIN SalesLT.Product p ON r.ProductID = p.ProductID
 WHERE r.ReviewText LIKE '%puncture%';
 GO

![16](images/16.png)
## Paso 9. Explorar el mantenimiento integrado
Las incrustaciones son una instantánea del texto original en el momento de su generación. Cuando el texto original cambia, la incrustación queda obsoleta y deja de reflejar el contenido actual. En esta sección, observará este problema y practicará la regeneración de incrustaciones.

Seleccione una reseña y observe su distancia de incrustación actual con respecto a una consulta conocida:

SQL
 -- Check distance of a specific review before update
 DECLARE @searchVector VECTOR(1536);
 SELECT @searchVector = AI_GENERATE_EMBEDDINGS('warm winter cycling gloves' USE MODEL my_embedding_model);

 SELECT
     r.ReviewID,
     r.ReviewTitle,
     r.ReviewText,
     VECTOR_DISTANCE('cosine', @searchVector, r.ReviewVector) AS DistanceBefore
 FROM dbo.ProductReview r
 WHERE r.ReviewID = 124;
 GO
![17](images/17.png)


📝 La reseña 124 trata sobre guantes de invierno abrigados. Tenga en cuenta el valor de la distancia. La incrustación actualmente refleja este contenido, por lo que la distancia debería ser pequeña.

Ahora actualiza el texto de la reseña con algo diferente. La inserción ya no es válida, ya que todavía refleja el texto original:

SQL
 -- Change the review text without updating the embedding
 UPDATE dbo.ProductReview
 SET ReviewText = 'These tires are the most puncture-resistant tires I have ever used. Over 3000 miles with zero flats on rough gravel roads.',
     ReviewTitle = N'Indestructible tires'
 WHERE ReviewID = 124;
 GO
Comprueba la distancia de nuevo. La incrustación aún refleja la antigua reseña de guantes, pero el texto ahora trata sobre neumáticos:

SQL
 -- Check distance after text change (embedding is stale)
 DECLARE @searchVector VECTOR(1536);
 SELECT @searchVector = AI_GENERATE_EMBEDDINGS('warm winter cycling gloves' USE MODEL my_embedding_model);

 SELECT
     r.ReviewID,
     r.ReviewTitle,
     r.ReviewText,
     VECTOR_DISTANCE('cosine', @searchVector, r.ReviewVector) AS DistanceAfterTextChange
 FROM dbo.ProductReview r
 WHERE r.ReviewID = 124;
 GO

![18](images/18.png)
📝 La distancia sigue siendo pequeña porque la incrustación no se ha actualizado. El vector aún representa "guantes de invierno cálidos" aunque el texto ahora describe neumáticos antipinchazos. Una búsqueda vectorial de guantes devolvería incorrectamente esta reseña de neumáticos. Por eso es importante el mantenimiento de la incrustación.

Regenerar la incrustación para la revisión actualizada:

SQL
 -- Regenerate the embedding to match the updated text
 UPDATE r
 SET r.ReviewVector = AI_GENERATE_EMBEDDINGS(
     p.Name + ' - ' + r.ReviewTitle + ': ' + r.ReviewText
     USE MODEL my_embedding_model)
 FROM dbo.ProductReview r
 INNER JOIN SalesLT.Product p ON r.ProductID = p.ProductID
 WHERE r.ReviewID = 124;
 GO
Verifique que la distancia ahora refleje el contenido actualizado:

SQL
 -- Check distance after embedding regeneration
 DECLARE @searchVector VECTOR(1536);
 SELECT @searchVector = AI_GENERATE_EMBEDDINGS('warm winter cycling gloves' USE MODEL my_embedding_model);

 SELECT
     r.ReviewID,
     r.ReviewTitle,
     r.ReviewText,
     VECTOR_DISTANCE('cosine', @searchVector, r.ReviewVector) AS DistanceAfterRegeneration
 FROM dbo.ProductReview r
 WHERE r.ReviewID = 124;
 GO
![19](images/19.png)
📝 La distancia ahora debería ser mucho mayor porque la incrustación refleja el contenido del neumático, no el del guante. El vector y el texto están sincronizados de nuevo. En producción, esta regeneración se automatizaría mediante desencadenadores, Seguimiento de cambios, Captura de datos de cambios o un proceso externo como Azure Functions. El enfoque adecuado depende de la frecuencia con la que cambian los datos y de la rapidez con la que las incrustaciones deben reflejar esos cambios.

Restaurar la revisión original para que los datos sean consistentes en laboratorios posteriores:

SQL
 -- Restore the original review text and regenerate the embedding
 UPDATE dbo.ProductReview
 SET ReviewTitle = N'Warm hands well below freezing',
     ReviewText = N'Rode through an entire winter with the Full-Finger Gloves and never had cold fingers even at minus 5 degrees with wind chill. The fleece lining is cozy without being bulky and I can still operate my brake levers precisely. Essential cold weather gear.'
 WHERE ReviewID = 124;
 GO

 -- Regenerate the embedding for the restored text
 UPDATE r
 SET r.ReviewVector = AI_GENERATE_EMBEDDINGS(
     p.Name + ' - ' + r.ReviewTitle + ': ' + r.ReviewText
     USE MODEL my_embedding_model)
 FROM dbo.ProductReview r
 INNER JOIN SalesLT.Product p ON r.ProductID = p.ProductID
 WHERE r.ReviewID = 124;
 GO