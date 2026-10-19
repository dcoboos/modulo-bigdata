## LABORATORIO 11

### OMITO PRIMERA PARTE DEL LABORATORIO YA QUE ESTOY USANDO EL MISMO MODELO Y RECURSO QUE EL LABORATORIO 10

Generate embeddings for each review by combining the product name, review title, and review text. The script processes reviews in batches of 30 with a short delay between batches to avoid API rate limits:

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

![1](images/1.png)
📝 This step may take a couple of minutes. The script processes 30 reviews per batch with a 2-second pause between batches. If the API returns a rate-limit error, it retries up to three times with a 5-second wait. The product name, review title, and review text are embedded together so that vector search can match on both the product being reviewed and the customer’s experience.

Verify that the embeddings were generated:

sql
 -- Check how many reviews have embeddings
 SELECT 
     COUNT(*) AS TotalReviews,
     COUNT(ReviewVector) AS ReviewsWithEmbeddings
 FROM dbo.ProductReview;
 GO
![2](images/2.png)
Enable preview features and create a vector index on the column for efficient approximate nearest neighbor (ANN) search:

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
📝 CREATE VECTOR INDEX creates a DiskANN-based approximate nearest neighbor (ANN) index, which is fundamentally different from a regular nonclustered index. DiskANN builds a graph structure that navigates through vectors to find close matches efficiently. The ALLOW_STALE_VECTOR_INDEX setting keeps the table writable. Without it, the table becomes read-only when a vector index exists. For large tables, the ANN index dramatically speeds up similarity search by avoiding a full scan of every row.

## Paso 2. Call the Azure OpenAI endpoint and generate a response

This step is the “G” in RAG, the generation step. You send the augmented prompt to Azure OpenAI and extract the answer.

Run the following script to complete the full RAG pipeline. Replace <your-openai-endpoint> with your endpoint name.

sql
 DECLARE @userQuestion NVARCHAR(1000) = 'Which tires last the longest and resist punctures?';
 DECLARE @questionVector VECTOR(1536);
 DECLARE @context NVARCHAR(MAX);
 DECLARE @payload NVARCHAR(MAX);
 DECLARE @response NVARCHAR(MAX);
 DECLARE @returnValue INT;

 -- Step 1: Convert the question to an embedding
 SELECT @questionVector = AI_GENERATE_EMBEDDINGS(@userQuestion USE MODEL my_embedding_model);

 -- Step 2: Retrieve relevant reviews using ANN vector search
 SET @context = (
     SELECT
         p.Name AS ProductName,
         p.ListPrice,
         pc.Name AS Category,
         r.Rating,
         r.ReviewTitle,
         r.ReviewText
     FROM VECTOR_SEARCH(
         TABLE = dbo.ProductReview AS r,
         COLUMN = ReviewVector,
         SIMILAR_TO = @questionVector,
         METRIC = 'cosine',
         TOP_N = 5
     ) AS vs
     INNER JOIN SalesLT.Product p 
         ON r.ProductID = p.ProductID
     INNER JOIN SalesLT.ProductCategory pc 
         ON p.ProductCategoryID = pc.ProductCategoryID
     FOR JSON PATH
 );

 -- Step 3: Build augmented prompt
 SET @payload = JSON_OBJECT(
     'messages': JSON_ARRAY(
         JSON_OBJECT(
             'role': 'system', 
             'content': 'You are an Adventure Works product assistant. Answer questions using only the provided product reviews and data. Mention specific customer experiences from the reviews when relevant. Be concise and helpful. If the data does not contain enough information, say so.'
         ),
         JSON_OBJECT(
             'role': 'user', 
             'content': 'Product reviews: ' + ISNULL(@context, '[]') + CHAR(10) + CHAR(10) + 'Customer question: ' + @userQuestion
         )
     ),
     'max_tokens': CAST(500 AS INT),
     'temperature': 0.5
 );

 -- Step 4: Call Azure OpenAI
 EXECUTE @returnValue = sp_invoke_external_rest_endpoint
     @url = N'https://<your-openai-endpoint>.openai.azure.com/openai/deployments/gpt-5.4-mini/chat/completions?api-version=2024-10-21',
     @method = 'POST',
     @payload = @payload,
     @credential = [https://<your-openai-endpoint>.openai.azure.com],
     @response = @response OUTPUT;

 -- Step 5: Extract and display the answer
 IF @returnValue = 0
 BEGIN
     DECLARE @answer NVARCHAR(MAX);
     SET @answer = JSON_VALUE(@response, '$.result.choices[0].message.content');
     SELECT @answer AS AssistantResponse;
 END
 ELSE
 BEGIN
     SELECT 
         @returnValue AS HttpStatus,
         JSON_VALUE(@response, '$.response.status.http.description') AS ErrorDescription;
 END
 GO

![3](images/3.png)

Test the stored procedure with a question about night riding safety:

![4](images/4.png)
sql
 DECLARE @response NVARCHAR(MAX);

 EXEC dbo.AskProductQuestion
     @Question = 'I ride before sunrise and after dark. What lights actually work well?',
     @Answer = @response OUTPUT;

 SELECT @response AS AssistantResponse;
 GO
Try a question about bike maintenance:

![4](images/4.png)

sql
 DECLARE @response NVARCHAR(MAX);

 EXEC dbo.AskProductQuestion
     @Question = 'How do I keep my bike maintained between shop visits?',
     @Answer = @response OUTPUT;

 SELECT @response AS AssistantResponse;
 GO
Test with a question about common complaints:
![5](images/5.png)
sql
 DECLARE @response NVARCHAR(MAX);

 EXEC dbo.AskProductQuestion
     @Question = 'What are the most common problems or complaints people have with their bikes?',
     @Answer = @response OUTPUT;

 SELECT @response AS AssistantResponse;
 GO

![6](images/6.png)
📝 Each call follows the same RAG pattern: convert the question to an embedding, use VECTOR_SEARCH with the DiskANN index to retrieve the most relevant reviews from the database, augment the prompt with that data, and generate a grounded response. The model’s answers should reference specific customer experiences from the reviews. Notice how vector search finds relevant reviews based on semantic meaning. For example, a question about “problems” retrieves low-rated reviews mentioning specific issues.

Try your own questions as well! The more you test with different queries, the better you understand how the RAG pipeline works and how the model uses the retrieved context to generate answers.



**Me sale error 404 debido a que por mi subscripcion de azure no puedo usar chatgpt-mini**