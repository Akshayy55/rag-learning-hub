# 09. Query-time retrieval: what happens when a user asks a question?

Retrieval is the online stage that finds document chunks relevant to a user's question.

## Step 1: receive and prepare the question

Example:

```text
How do I configure authentication for the internal API?
```

Depending on the application, query preparation may:
- trim whitespace;
- detect language;
- resolve conversation references;
- rewrite an ambiguous question;
- extract filters or entities;
- expand the query into alternate search phrases.

Do not rewrite a question in a way that changes its intent.

## Step 2: create the query embedding

The query embedding model converts the question into a vector. Use a compatible embedding model with the one used for document chunks.

Conceptually:

```python
query_vector = embedding_model.embed_query(
    "How do I configure authentication for the internal API?"
)
```

This is query embedding. It is not rebuilding the document index.

## Step 3: search the existing vector index

The vector store compares the query vector with stored document vectors using the configured distance/similarity method and index.

Conceptually:

```python
results = collection.query(
    query_embeddings=[query_vector],
    n_results=5
)
```

## Step 4: receive candidate chunks

The database returns candidate documents and may include IDs, metadata and distances/scores. The application should inspect what the score means for the selected metric.

## Query-time retrieval vs document indexing

| Document indexing (offline) | Query-time retrieval (online) |
|---|---|
| Operates on document chunks | Operates on a user's question |
| Embeds each document chunk | Embeds the question |
| Stores vectors and metadata | Searches stored vectors |
| Builds/updates searchable index | Uses the existing index |
| Usually happens on ingest/update | Happens for each question |

## Is query embedding an index type?

No. HNSW, IVF, Flat and DiskANN are vector search/indexing approaches. Query embedding is the process that turns the user's question into a vector. It is an input to the search operation, not another index type.

## What is the retriever?

A retriever is the application/framework component that accepts a query and returns relevant documents. It may call a vector store, lexical search engine, hybrid search system or a combination.

A vector database is storage/search infrastructure. A retriever is the layer that orchestrates how the application asks for relevant documents and applies filters or result handling.

## Interview answer

"At query time, we preprocess the question, create its embedding using the compatible embedding model, and search the vector index created during ingestion. The retriever returns candidate chunks and metadata. Query embedding is not indexing; it is the representation used to search the existing index."
