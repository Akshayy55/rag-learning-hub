# 07. Vector databases: what is stored and why?

A vector database stores vector embeddings and provides operations to search for vectors that are similar to a query vector. It often stores the original text and metadata alongside the vector.

## What does one record contain?

Conceptually:

```json
{
  "id": "vehicle-guide-page-12-chunk-3",
  "document": "Before deploying, obtain approval from the platform owner.",
  "embedding": [0.12, -0.41, 0.77],
  "metadata": {
    "source": "vehicle-guide.pdf",
    "page": 12,
    "department": "Engineering",
    "version": "3"
  }
}
```

The vector values above are illustrative. A real vector has many dimensions.

- **ID:** unique identity of the chunk.
- **Document/text:** content that can be returned to the LLM.
- **Embedding:** numerical representation used for similarity search.
- **Metadata:** source, page, category, version and filtering fields.

## What happens when a chunk is inserted?

1. The application sends an ID, text, vector and metadata.
2. The vector store persists them.
3. The database updates its internal data structures and search index.
4. Later, a query vector can be searched against the collection.

The vector database is not the embedding model. The embedding model creates vectors; the database stores and searches them.

## Common technologies

| Technology | Typical positioning |
|---|---|
| Chroma | Convenient local development and prototypes |
| FAISS | Similarity-search library; not by itself a full managed database |
| Pinecone | Managed vector database service |
| Weaviate | Vector database with filtering and hybrid capabilities |
| Milvus | Vector database designed for scalable workloads |
| Qdrant | Vector search with payload/metadata filtering |
| PostgreSQL + pgvector | Vector search alongside relational data |

Selection depends on scale, filtering, hybrid search, operations, hosting, latency, cost, reliability and team skills.

## Chroma example

```python
import chromadb

client = chromadb.PersistentClient(path="./chroma_data")

collection = client.get_or_create_collection(
    name="engineering_docs",
    metadata={"hnsw:space": "cosine"}
)
```

Then add records:

```python
collection.upsert(
    ids=["chunk-001"],
    documents=["Deployment requires an approved release ticket."],
    embeddings=[[0.1, 0.2, 0.3]],  # illustrative only; real dimension must match
    metadatas=[{"source": "release-guide.pdf", "page": 4}]
)
```

Query:

```python
result = collection.query(
    query_embeddings=[[0.11, 0.19, 0.31]],
    n_results=3
)
```

The example vectors are tiny placeholders to explain the API shape, not useful production embeddings. Use vectors from your selected embedding model.

## Can SQL and vector databases be used together?

Yes. A relational database can store users, permissions, document status, transactions and business entities. A vector store can store chunk embeddings and semantic-search metadata. A system may use both.

## Metadata filtering

Suppose a user belongs to the Engineering department. Retrieval may need to filter to documents the user is allowed to access. The allowed filter must come from trusted server-side identity and authorization logic. Do not accept a user-supplied `department=Engineering` parameter as proof of permission.

## Interview answer

"A vector database stores the embeddings of document chunks along with their text and metadata. It maintains a search structure so that, when a query vector arrives, it can return nearby vectors and their associated passages. The embedding model creates vectors; the vector database stores and searches them."
