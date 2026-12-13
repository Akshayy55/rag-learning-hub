# 06. Embeddings: converting text into vectors

An embedding model converts text into a numerical vector. The vector is intended to represent semantic information so that related texts can be found near one another in vector space.

## Simple intuition

Consider these sentences:

- "How can I reset my password?"
- "I forgot my login password. How do I change it?"
- "What is the capital of France?"

The first two express similar intent even though the exact words differ. A good semantic embedding model should place the first two closer together than either is to the third.

A vector may look like:

```text
[0.12, -0.41, 0.77, 0.08, ...]
```

These values are illustrative. Real embedding vectors typically have many dimensions.

## Document embeddings and query embeddings

During ingestion, embed every document chunk and store its vector.

At query time, embed the user's question with a compatible model. Then compare the query vector with stored document vectors.

**Important:** the document vectors are generally precomputed; the query vector is generated for each search. They must belong to compatible embedding spaces.

## Common model options

- Hosted embedding APIs, such as OpenAI embedding models.
- Sentence Transformers models, such as `all-MiniLM-L6-v2`.
- BGE and E5 model families.
- Domain-specific or multilingual embedding models.

The right model depends on:
- retrieval quality on your domain;
- language coverage;
- vector dimensions;
- latency and throughput;
- hosting cost;
- privacy and deployment constraints;
- model license and operational requirements.

## OpenAI vs local embeddings

| Hosted API | Local model |
|---|---|
| Simple integration | More infrastructure responsibility |
| Managed model serving | You control deployment |
| Usage-based cost | Compute and operations cost |
| Text is sent to provider | Can keep inference inside your environment |
| Provider controls model updates | You control model version |

Check current model names, dimensions, pricing, limits and API behavior in the provider's documentation before implementation.

## Similarity and distance

### Cosine similarity

Compares the angle between vectors. It is often used for semantic similarity. Higher cosine similarity generally means more similar direction.

### Dot product

Multiplies corresponding dimensions and sums them. Its behavior depends on vector normalization.

### Euclidean distance

Measures straight-line distance between vectors. Lower distance generally means closer vectors.

A vector database may return a **distance**, not a similarity. For some metrics lower is better. Never assume a returned score is a probability or interpret it without checking the metric.

## Critical consistency rule

Use the same embedding model and compatible preprocessing for documents and queries. If you switch to a model with a different vector space or dimension, you generally need to re-embed the corpus into a new compatible collection/index. Do not compare vectors from unrelated embedding spaces.

## Example using an embedding API

```python
from openai import OpenAI

client = OpenAI()

def embed_texts(texts):
    response = client.embeddings.create(
        model="text-embedding-3-small",
        input=texts
    )
    return [item.embedding for item in response.data]

document_vectors = embed_texts([
    "Reset a password from the account settings page.",
    "Production deployment requires approval."
])

query_vector = embed_texts([
    "Where can I change my password?"
])[0]
```

Model identifiers are examples; verify the current provider documentation and your account's available models.

## Interview answer

"An embedding model maps a text passage to a dense numerical vector. During ingestion, I create and store embeddings for chunks. At query time, I embed the user's question using the compatible model and perform similarity search against the stored document vectors."
