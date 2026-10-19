## LABORATORIO 10

## Paso 1. Aprovisionar una base de datos SQL de Azure

![1](images/1.png)

## Paso 2. Cree un proyecto Foundry e implemente modelos Azure OpenAI

Crea un nuevo proyecto:

Si se muestra el nombre de un proyecto en la esquina superior izquierda, selecciónelo y luego seleccione Crear nuevo proyecto. Si no existe ningún proyecto, seleccione + Crear proyecto desde la página de inicio.
Ingrese el nombre de un proyecto (por ejemplo, proj-sqlailab).
Ampliar opciones avanzadas. Seleccione el mismo grupo de suscripciones y recursos que utilizó para su base de datos Azure SQL y elija una región donde estén disponibles los modelos Azure OpenAI.
Seleccione Crear. Si aparece un mensaje que dice Vamos, seleccione Vamos.

![2](images/2.png)

**Implementar modelos OpenAI de Azure**

A continuación, implementemos el modelo de incrustación de texto 3-pequeño.

Ahora implemente el modelo de incrustación. Seleccione Descubrir en la navegación superior y busque text-embedding-3-small. Selecciónelo de los resultados de búsqueda.
En la página de detalles del modelo, seleccione el menú desplegable Implementar y elija Configuración predeterminada.
Si aparece un cuadro de diálogo Seleccionar un proyecto para implementar, seleccione la misma región y proyecto que antes y seleccione Continuar.
Una vez completada la implementación, el modelo ahora está implementado.

Seleccione Construir > Modelos en la navegación superior para verificar que aparezcan ambas implementaciones.

![3](images/3.png)

**Recuperar el punto final de Azure OpenAI**

Ahora recupere el punto final de Azure OpenAI que necesita para los pasos de T-SQL más adelante.

En el portal de Azure, navegue hasta su grupo de recursos y seleccione el recurso Foundry que se creó con su proyecto (por ejemplo, proj-sqlailab-resource).
En el menú de la izquierda, seleccione Gestión de recursos > Claves y punto final. Seleccione la pestaña OpenAI y anote la URL del punto final (por ejemplo, ). Necesitará el nombre del punto final (la parte anterior) más adelante.https://proj-sqlailab-resource.openai.azure.com/.openai.azure.com

![4](images/4.png)

## Paso 3. Configurar el acceso de identidad administrado

En el portal de Azure, navegue hasta el servidor SQL que creó anteriormente (el servidor lógico, no la base de datos).
En el menú de la izquierda, seleccione Seguridad > Identidad.
En Identidad administrada asignada al sistema, configure Estado en Activado y seleccione Guardar.
Una vez que la identidad administrada esté habilitada en su servidor SQL, navegue hasta su recurso Azure OpenAI (por ejemplo, adventureworks-openai).
En el menú de la izquierda, seleccione Control de acceso (IAM).
Seleccione + Agregar y luego seleccione Agregar asignación de rol.
En la pestaña Rol, busque y seleccione Usuario de OpenAI de Cognitive Services, luego seleccione Siguiente.
En la pestaña Miembros, seleccione Identidad administrada, luego seleccione + Seleccionar miembros.
En el panel Seleccionar identidades administradas, configure Identidad administrada en el servidor SQL, seleccione su servidor SQL de la lista y luego seleccione Seleccionar.
Seleccione Revisar + asignar dos veces para completar la asignación de roles.

![5](images/5.png)

## Paso 4. Crear la tabla ProductReview

La base de datos de muestra de AdventureWorksLT contiene información del producto pero no reseñas de clientes. En este paso, descarga y ejecuta un script que crea una tabla ProductReview con 140 reseñas realistas en muchas categorías de productos. Estas revisiones proporcionan datos de texto enriquecidos para realizar búsquedas mediante búsqueda de texto completo, vectorial e híbrida.

Conéctese a su base de datos Azure SQL mediante Visual Studio Code (con la extensión SQL Server) o SQL Server Management Studio.


Descargue el script de revisión de product-reviews-insert.sql y guárdelo localmente.
Abra el archivo descargado y ejecute el script completo en su base de datos AdventureWorksLT.
Verifique que la tabla haya sido creada y completada ejecutando:

sql
 SELECT COUNT(*) AS TotalReviews FROM dbo.ProductReview;
 GO

![6](images/6.png)

## Paso 5. Cree una credencial con alcance de base de datos y un modelo externo para incrustaciones

Configure las credenciales y la referencia del modelo necesarias para llamar a Azure OpenAI desde T-SQL. Usted crea una única credencial utilizando la identidad administrada asignada por el sistema de su Azure SQL Server. Esta credencial es utilizada tantoCREATE EXTERNAL MODEL (para incrustaciones) comosp_invoke_external_rest_endpoint (para completar el chat) y elimina la necesidad de claves API.


Para crear una credencial con alcance de base de datos utilizando una identidad administrada, abra una nueva ventana de consulta y ejecute el siguiente script. Reemplace<your-openai-endpoint> con el nombre del punto final que anotó en la pestaña OpenAI (por ejemplo, si su punto final es , use proj-sqlailab-resource).https://proj-sqlailab-resource.openai.azure.com/

sql
 -- Create a database master key if one doesn't exist
 IF NOT EXISTS (SELECT * FROM sys.symmetric_keys WHERE name = '##MS_DatabaseMasterKey##')
     CREATE MASTER KEY ENCRYPTION BY PASSWORD = '<8YkkuGFiWUQM4D7PqQenGP13OmIyLsI8mz8xijiqfEzJoLzVeXjLJQQJ99CJACgEuAYXJ3w3AAAAACOGdpXU>';
 GO

 -- Create a credential using Managed Identity
 CREATE DATABASE SCOPED CREDENTIAL [https://<https://proj-sqlailab-dc.openai.azure.com/>.openai.azure.com]
 WITH IDENTITY = 'Managed Identity', SECRET = '{"resourceid":"https://cognitiveservices.azure.com"}';
 GO

![7](images/7.png)

Ahora cree una referencia de modelo externa para el modelo de incrustación. Esta referencia le permite utilizarAI_GENERATE_EMBEDDINGS directamente en T-SQL. Reemplace con<your-openai-endpoint> el nombre de su punto final.

sql
 -- Create an external model reference for embeddings
 CREATE EXTERNAL MODEL my_embedding_model
 WITH (
     LOCATION = 'https://<https://proj-sqlailab-dc.openai.azure.com/>.openai.azure.com/openai/deployments/text-embedding-3-small/embeddings?api-version=2024-10-21',
     API_FORMAT = 'Azure OpenAI',
     MODEL_TYPE = EMBEDDINGS,
     MODEL = 'text-embedding-3-small',
     CREDENTIAL = [https://<https://proj-sqlailab-dc.openai.azure.com/>.openai.azure.com]
 );
 GO

![8](images/8.png)

## Paso 6. Agregue una columna vectorial y genere incrustaciones

En esta sección, agrega una columna vectorial a la tabla ProductReview, genera incrustaciones para el texto de revisión y crea un índice vectorial para una búsqueda de similitud eficiente.

Primero, agregue una columna vectorial a ladbo.ProductReview tabla para almacenar incrustaciones de reseñas:

sql
 -- Add a vector column to store review text embeddings
 ALTER TABLE dbo.ProductReview
 ADD ReviewVector VECTOR(1536);
 GO

![9](images/9.png)

Genere incrustaciones para cada reseña combinando el nombre del producto, el título de la reseña y el texto de la reseña. El script procesa revisiones en lotes de 30 con un breve retraso entre lotes para evitar límites de velocidad de API:

sql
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
             USE MODEL my_embedding_model)
         FROM dbo.ProductReview r
         INNER JOIN SalesLT.Product p ON r.ProductID = p.ProductID
         WHERE r.ReviewVector IS NULL;

         SET @rowsUpdated = @@ROWCOUNT;

         -- Brief pause between batches to respect API rate limits
         IF @rowsUpdated > 0
             WAITFOR DELAY '00:00:02';
     END TRY
     BEGIN CATCH
         SET @retryCount += 1;
         IF @retryCount <= @maxRetries
         BEGIN
             PRINT 'Rate limited. Retrying in 5 seconds... (Attempt ' 
                 + CAST(@retryCount AS NVARCHAR(10)) + ' of ' 
                 + CAST(@maxRetries AS NVARCHAR(10)) + ')';
             WAITFOR DELAY '00:00:05';
             GOTO RETRY;
         END
         ELSE
             THROW;
     END CATCH
 END
 GO

![10](images/10.png)

Verifique que se hayan generado las incrustaciones:

sql
 -- Check how many reviews have embeddings
 SELECT 
     COUNT(*) AS TotalReviews,
     COUNT(ReviewVector) AS ReviewsWithEmbeddings
 FROM dbo.ProductReview;
 GO

![11](images/11.png)

Habilite las funciones de vista previa y cree un índice vectorial en la columna para una búsqueda eficiente aproximada del vecino más cercano (ANN):

sql
 -- Enable preview features required for vector indexes
 ALTER DATABASE SCOPED CONFIGURATION SET PREVIEW_FEATURES = ON;
 GO

 -- Allow the table to remain writable after vector index creation
 ALTER DATABASE SCOPED CONFIGURATION SET ALLOW_STALE_VECTOR_INDEX = ON;
 GO

 -- Create a DiskANN vector index for fast approximate nearest neighbor search
 CREATE VECTOR INDEX IX_Review_ReviewVector
 ON dbo.ProductReview(ReviewVector)
 WITH (METRIC = 'cosine', TYPE = 'DISKANN');
 GO
![12](images/12.png)

## Paso 7. Crear un índice de texto completo

La búsqueda de texto completo requiere un índice de texto completo en las columnas de texto que desea buscar. En esta sección, crea un catálogo de texto completo y un índice en las columnas y de la tabla.ReviewTitleReviewTextProductReview

Crear un catálogo de texto completo y un índice de texto completo:

sql
 -- Create a full-text catalog
 CREATE FULLTEXT CATALOG ProductReviewCatalog AS DEFAULT;
 GO

 -- Create a full-text index on ReviewTitle and ReviewText
 CREATE FULLTEXT INDEX ON dbo.ProductReview
 (
     ReviewTitle LANGUAGE 1033,
     ReviewText LANGUAGE 1033
 )
 KEY INDEX PK_ProductReview
 ON ProductReviewCatalog
 WITH (CHANGE_TRACKING AUTO);
 GO
![13](images/13.png)

📝KEY INDEX Deben hacer referencia al índice único en la clave principal de la tabla. especifica inglés, lo que permite la coincidencia flexiva (por ejemplo, “ride” matching “riding”).LANGUAGE 1033 mantiene el índice actualizado a medida que cambian los datos.CHANGE_TRACKING AUTO

Verifique que se haya creado y completado el índice de texto completo:

sql
 -- Check full-text index status
 SELECT 
     OBJECTPROPERTY(OBJECT_ID('dbo.ProductReview'), 'TableFullTextPopulateStatus') AS PopulateStatus,
     OBJECTPROPERTY(OBJECT_ID('dbo.ProductReview'), 'TableHasActiveFulltextIndex') AS HasActiveIndex;
 GO
![14](images/14.png)

📝 APopulateStatus de 0 significa que el índice de texto completo está completamente completo y listo para consultas. Un valor de 1 significa que la población aún está en progreso. debería ser 1.HasActiveIndex

## Paso 8. Búsqueda con predicados de texto completo

La búsqueda de texto completo utiliza predicados comoCONTAINS yFREETEXT para consultar el índice de texto completo. busca palabras o frases exactas.CONTAINS coincide automáticamente con las formas e inflexiones de las palabras.FREETEXT

Úselo paraCONTAINS buscar reseñas que mencionen una palabra específica:

sql
 -- Find reviews that contain the word "puncture"
 SELECT 
     r.ReviewTitle,
     r.ReviewText,
     r.Rating,
     p.Name AS ProductName
 FROM dbo.ProductReview r
 INNER JOIN SalesLT.Product p ON r.ProductID = p.ProductID
 WHERE CONTAINS(r.ReviewText, 'puncture');
 GO

![15](images/15.png)

📝CONTAINS busca en el índice de texto completo la palabra exacta “punción.” Devuelve solo reseñas donde aparece esa palabra específica.

ÚseloFREETEXT para buscar una frase. amplía automáticamente los términos de búsqueda para incluir formas flexivas:FREETEXT

sql
 -- Find reviews about gloves and warmth
 SELECT TOP 10
     r.ReviewTitle,
     r.ReviewText,
     r.Rating,
     p.Name AS ProductName
 FROM dbo.ProductReview r
 INNER JOIN SalesLT.Product p ON r.ProductID = p.ProductID
 WHERE FREETEXT(r.ReviewText, 'warm gloves for cold winter commuting');
 GO

![16](images/16.png)

📝 manejaFREETEXT inflexiones, por lo que “cálido” puede coincidir con “calor” o “calentamiento,” y “desplazamiento” puede coincidir con “desplazamiento” o “viajero.” También elimina palabras clave como “para” y “el.” Compare esto conCONTAINS , que requeriría que especifique cada forma de palabra explícitamente. Úselo ya que las frases amplias pueden coincidir con muchas filas.TOPFREETEXT

FREETEXT es más flexible, pero podría arrojar resultados menos relevantes si la frase de búsqueda es demasiado amplia. le brinda más control pero requiere consultas más precisas.CONTAINS

ÚseloCONTAINSTABLE para obtener resultados clasificados con puntuaciones de relevancia:

sql
 -- Search with ranking scores
 SELECT TOP 10
     r.ReviewTitle,
     r.ReviewText,
     r.Rating,
     p.Name AS ProductName,
     ft.[RANK] AS FullTextRank
 FROM dbo.ProductReview r
 INNER JOIN SalesLT.Product p ON r.ProductID = p.ProductID
 INNER JOIN CONTAINSTABLE(dbo.ProductReview, (ReviewTitle, ReviewText), 
     'FORMSOF(INFLECTIONAL, mountain) AND FORMSOF(INFLECTIONAL, trail)') AS ft
     ON r.ReviewID = ft.[KEY]
 ORDER BY ft.[RANK] DESC;
 GO

![17](images/17.png)

📝CONTAINSTABLE devuelve una tabla con una columnaKEY (que coincide con la clave principal) y unaRANK columna que indica qué tan bien coincide cada fila. coincidencias “montaña,” “montañas,” y otras formas flexivas.FORMSOF(INFLECTIONAL, mountain) ANDEl operador requiere que aparezcan ambos términos.

Utilice una búsqueda de prefijos para encontrar reseñas donde las palabras comiencen con caracteres específicos:

sql
 -- Find reviews with words starting with "comfort"
    SELECT 
        r.ReviewTitle,
        r.ReviewText,
        r.Rating,
        p.Name AS ProductName
    FROM dbo.ProductReview r
    INNER JOIN SalesLT.Product p ON r.ProductID = p.ProductID
    WHERE CONTAINS(r.ReviewText, '"comfort*"');
    GO
📝 La búsqueda de prefijos"comfort*" coincide con “comodidad,” “cómodo,” “cómodamente,” y cualquier otra palabra que comience con “comodidad.” Esto es útil cuando desea capturar variaciones de una palabra raíz sin enumerar todas las formas.

![18](images/18.png)

## Paso 9. Búsqueda con similitud vectorial

La búsqueda vectorial encuentra reseñas basadas en el significado semántico del texto, no solo en coincidencias de palabras clave. Una pregunta sobre “mantener las bebidas frías durante un viaje” puede encontrar reseñas sobre botellas de agua incluso si esas palabras exactas no aparecen.

Úselo VECTOR_DISTANCE para buscar exactamente el vecino más cercano. Esta opción calcula la distancia del coseno entre la incrustación de la consulta y cada revisión:

sql
 -- Exact vector search using VECTOR_DISTANCE
 DECLARE @searchText NVARCHAR(1000) = 'comfortable seat for long distance touring';
 DECLARE @searchVector VECTOR(1536);

 SELECT @searchVector = AI_GENERATE_EMBEDDINGS(@searchText USE MODEL my_embedding_model);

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

![19](images/19.png)

📝VECTOR_DISTANCE calcula la distancia del coseno entre dos vectores. Los valores más bajos significan una mayor similitud. Esta función escanea cada fila de la tabla, lo que funciona bien para conjuntos de datos más pequeños. Tenga en cuenta que los resultados incluyen reseñas sobre bicicletas de turismo y comodidad del sillín, incluso si no contienen las palabras exactas “asiento cómodo”

ÚseloVECTOR_SEARCH con el índice DiskANN para la búsqueda aproximada del vecino más cercano (ANN). Este índice está optimizado para grandes conjuntos de datos y proporciona resultados más rápidos:

sql
 -- Approximate vector search using VECTOR_SEARCH with DiskANN index
 DECLARE @searchText NVARCHAR(1000) = 'something to keep me visible when riding at night';
 DECLARE @searchVector VECTOR(1536);

 SELECT @searchVector = AI_GENERATE_EMBEDDINGS(@searchText USE MODEL my_embedding_model);

 SELECT
     p.Name AS ProductName,
     r.ReviewTitle,
     r.ReviewText,
     r.Rating,
     pc.Name AS Category,
     vs.distance AS Distance
 FROM VECTOR_SEARCH(
     TABLE = dbo.ProductReview AS r,
     COLUMN = ReviewVector,
     SIMILAR_TO = @searchVector,
     METRIC = 'cosine',
     TOP_N = 5
 ) AS vs
 INNER JOIN SalesLT.Product p 
     ON r.ProductID = p.ProductID
 INNER JOIN SalesLT.ProductCategory pc 
     ON p.ProductCategoryID = pc.ProductCategoryID
 ORDER BY vs.distance;
 GO
![20](images/20.png)

📝VECTOR_SEARCH utiliza el índice DiskANN para encontrar vecinos más cercanos aproximados sin escanear cada fila. La consulta describe un concepto (“visible cuando se conduce de noche”) en lugar de palabras clave específicas. La búsqueda vectorial encuentra reseñas sobre luces, equipos reflectantes y visibilidad incluso cuando esas palabras no aparecen en el texto de búsqueda.

Verifique los metadatos vectoriales usando VECTORPROPERTY:

sql
 -- Inspect vector metadata
 SELECT TOP 1
     VECTORPROPERTY(ReviewVector, 'Dimensions') AS VectorDimensions,
     VECTORPROPERTY(ReviewVector, 'BaseType') AS VectorBaseType
 FROM dbo.ProductReview
 WHERE ReviewVector IS NOT NULL;
 GO
![21](images/21.png)

📝VECTORPROPERTY devuelve metadatos sobre una columna vectorial. Esto es útil para validar que sus vectores tengan el número esperado de dimensiones y confirmar el tipo de datos.

## Paso 10. Combine la búsqueda de texto completo y vectorial con la búsqueda híbrida

La búsqueda de texto completo es excelente para encontrar palabras clave exactas, pero omite documentos que expresan la misma idea de manera diferente. La búsqueda vectorial captura el significado semántico pero puede pasar por alto términos importantes especificados por el usuario. La búsqueda híbrida ejecuta ambos enfoques y fusiona los resultados utilizando Reciprocal Rank Fusion (RRF).

RRF combina resultados clasificados de diferentes fuentes utilizando posiciones de rango en lugar de puntuaciones brutas. La fórmula1/(k + rank) convierte los rangos en puntuaciones, dondek hay una constante de suavizado (normalmente 60). Los elementos que aparecen en ambos conjuntos de resultados obtienen puntuaciones combinadas más altas, lo que eleva los resultados más relevantes a la cima.

Ejecute la siguiente consulta de búsqueda híbrida que combina búsqueda de texto completo y vectorial utilizando RRF:

sql
 DECLARE @searchText NVARCHAR(1000) = 'durable tires that resist punctures on rough terrain';
 DECLARE @searchVector VECTOR(1536);
 DECLARE @topN INT = 50;
 DECLARE @rrfK INT = 60;

 -- Generate embedding for the search phrase
 SELECT @searchVector = AI_GENERATE_EMBEDDINGS(@searchText USE MODEL my_embedding_model);

 -- Run hybrid search with RRF
 WITH keyword_search AS (
     SELECT TOP(@topN)
         r.ReviewID,
         RANK() OVER (ORDER BY ft.[RANK] DESC) AS keyword_rank
     FROM dbo.ProductReview r
     INNER JOIN FREETEXTTABLE(dbo.ProductReview, (ReviewTitle, ReviewText), @searchText) AS ft
         ON r.ReviewID = ft.[KEY]
 ),
 vector_search AS (
     SELECT TOP(@topN)
         ReviewID,
         RANK() OVER (ORDER BY distance) AS vector_rank
     FROM (
         SELECT 
             r.ReviewID,
             vs.distance
         FROM VECTOR_SEARCH(
             TABLE = dbo.ProductReview AS r,
             COLUMN = ReviewVector,
             SIMILAR_TO = @searchVector,
             METRIC = 'cosine',
             TOP_N = 50
         ) AS vs
     ) AS similar_reviews
 ),
 combined AS (
     SELECT
         COALESCE(ks.ReviewID, vs.ReviewID) AS ReviewID,
         ks.keyword_rank,
         vs.vector_rank,
         COALESCE(1.0 / (@rrfK + ks.keyword_rank), 0.0) +
         COALESCE(1.0 / (@rrfK + vs.vector_rank), 0.0) AS rrf_score
     FROM keyword_search ks
     FULL OUTER JOIN vector_search vs ON ks.ReviewID = vs.ReviewID
 )
 SELECT TOP 10
     p.Name AS ProductName,
     r.ReviewTitle,
     r.ReviewText,
     r.Rating,
     c.keyword_rank,
     c.vector_rank,
     c.rrf_score
 FROM combined c
 INNER JOIN dbo.ProductReview r ON c.ReviewID = r.ReviewID
 INNER JOIN SalesLT.Product p ON r.ProductID = p.ProductID
 ORDER BY c.rrf_score DESC;
 GO

![22](images/22.png)

📝 Esta consulta ejecuta búsqueda de texto completo y vectorial en paralelo utilizando CTE. El keyword_search CTE se utilizaFREETEXTTABLE para clasificar las reseñas por relevancia BM25. El vector_search CTE se utilizaVECTOR_SEARCH para clasificar reseñas incorporando similitud. Elcombined CTE une ambos conjuntos de resultados con aFULL OUTER JOIN y calcula la puntuación RRF. Las reseñas que aparecen en ambas listas obtienen puntuaciones combinadas más altas. La versión final muestraSELECT los 10 resultados principales ordenados por puntuación RRF, lo que muestra qué revisiones obtuvieron buenos resultados en ambos métodos de búsqueda.

Examine las columnas de salida. Las filas donde ambos valores y tienen se encontraron mediante ambos métodos de búsqueda y tienden a tener las puntuaciones RRF más altas. Las filas con a en una columna de rango se encontraron mediante un solo método.keyword_rankvector_rankNULL

## Paso 11. Compare los tres enfoques de búsqueda

Para comprender las fortalezas de cada enfoque, ejecute la misma pregunta a través de los tres métodos de búsqueda y compare los resultados.

Realice una búsqueda de texto completo de una bicicleta familiar cómoda:

sql
 -- Full-text search only
 SELECT TOP 5
     p.Name AS ProductName,
     r.ReviewTitle,
     r.ReviewText,
     r.Rating,
     ft.[RANK] AS FullTextRank
 FROM dbo.ProductReview r
 INNER JOIN SalesLT.Product p ON r.ProductID = p.ProductID
 INNER JOIN FREETEXTTABLE(dbo.ProductReview, (ReviewTitle, ReviewText), 
     'comfortable bike for long weekend rides with the family') AS ft
     ON r.ReviewID = ft.[KEY]
 ORDER BY ft.[RANK] DESC;
 GO

![23](images/23.png)

Ejecute una búsqueda vectorial con la misma pregunta:

sql
 -- Vector search only
 DECLARE @searchText NVARCHAR(1000) = 'comfortable bike for long weekend rides with the family';
 DECLARE @searchVector VECTOR(1536);

 SELECT @searchVector = AI_GENERATE_EMBEDDINGS(@searchText USE MODEL my_embedding_model);

 SELECT
     p.Name AS ProductName,
     r.ReviewTitle,
     r.ReviewText,
     r.Rating,
     vs.distance AS Distance
 FROM VECTOR_SEARCH(
     TABLE = dbo.ProductReview AS r,
     COLUMN = ReviewVector,
     SIMILAR_TO = @searchVector,
     METRIC = 'cosine',
     TOP_N = 5
 ) AS vs
 INNER JOIN SalesLT.Product p 
     ON r.ProductID = p.ProductID
 ORDER BY vs.distance;
 GO
Ejecute la búsqueda híbrida con la misma pregunta:

![24](images/24.png)

sql
 -- Hybrid search with RRF
 DECLARE @searchText NVARCHAR(1000) = 'comfortable bike for long weekend rides with the family';
 DECLARE @searchVector VECTOR(1536);
 DECLARE @topN INT = 50;
 DECLARE @rrfK INT = 60;

 SELECT @searchVector = AI_GENERATE_EMBEDDINGS(@searchText USE MODEL my_embedding_model);

 WITH keyword_search AS (
     SELECT TOP(@topN)
         r.ReviewID,
         RANK() OVER (ORDER BY ft.[RANK] DESC) AS keyword_rank
     FROM dbo.ProductReview r
     INNER JOIN FREETEXTTABLE(dbo.ProductReview, (ReviewTitle, ReviewText), @searchText) AS ft
         ON r.ReviewID = ft.[KEY]
 ),
 vector_search AS (
     SELECT TOP(@topN)
         ReviewID,
         RANK() OVER (ORDER BY distance) AS vector_rank
     FROM (
         SELECT 
             r.ReviewID,
             vs.distance
         FROM VECTOR_SEARCH(
             TABLE = dbo.ProductReview AS r,
             COLUMN = ReviewVector,
             SIMILAR_TO = @searchVector,
             METRIC = 'cosine',
             TOP_N = 50
         ) AS vs
     ) AS similar_reviews
 ),
 combined AS (
     SELECT
         COALESCE(ks.ReviewID, vs.ReviewID) AS ReviewID,
         ks.keyword_rank,
         vs.vector_rank,
         COALESCE(1.0 / (@rrfK + ks.keyword_rank), 0.0) +
         COALESCE(1.0 / (@rrfK + vs.vector_rank), 0.0) AS rrf_score
     FROM keyword_search ks
     FULL OUTER JOIN vector_search vs ON ks.ReviewID = vs.ReviewID
 )
 SELECT TOP 5
     p.Name AS ProductName,
     r.ReviewTitle,
     r.ReviewText,
     r.Rating,
     c.keyword_rank,
     c.vector_rank,
     c.rrf_score
 FROM combined c
 INNER JOIN dbo.ProductReview r ON c.ReviewID = r.ReviewID
 INNER JOIN SalesLT.Product p ON r.ProductID = p.ProductID
 ORDER BY c.rrf_score DESC;
 GO

![25](images/25.png)