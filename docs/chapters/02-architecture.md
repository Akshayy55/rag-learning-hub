# 02. Complete RAG architecture: offline and online workflows

The most important architecture concept is to separate **document preparation** from **answering a user's question**.

## A. Offline workflow: ingestion and indexing

This usually runs when documents are first added, updated or reprocessed.

```mermaid
flowchart LR
    A[PDF / DOCX / HTML / CSV / DB] --> B[Loader]
    B --> C[Text extraction]
    C --> D[Cleaning and normalization]
    D --> E[Metadata attachment]
    E --> F[Chunking]
    F --> G[Embedding model]
    G --> H[(Vector DB)]
    H --> I[Vector index maintained]
```

Detailed sequence:

1. A user or scheduled job supplies a document.
2. The loader reads the file or source system.
3. The extractor converts its contents into text or structured records.
4. Preprocessing removes noise while preserving meaning.
5. Metadata is attached: source, page, title, version, tenant, timestamps, access scope, and so on.
6. Chunking divides long content into passages.
7. An embedding model converts each chunk into a vector.
8. The database stores the vector together with its text and metadata.
9. The vector database creates or updates its internal search index.

The document vectors are normally precomputed. You do not need to re-embed every document each time a user asks a question.

## B. Online workflow: question answering

```mermaid
flowchart TD
    A[User question] --> B[Validate / rewrite query]
    B --> C[Query embedding]
    C --> D[Search vector index]
    D --> E[Top-K candidates]
    E --> F[Optional reranker]
    F --> G[Final context selection]
    G --> H[Prompt construction]
    H --> I[LLM]
    I --> J[Answer with sources]
```

Detailed sequence:

1. Receive the question.
2. Optionally normalize, classify or rewrite it.
3. Generate an embedding for the question using a compatible embedding model.
4. Search the existing vector index.
5. Retrieve the Top-K candidate chunks.
6. Optionally rerank those candidates.
7. Select a final set of evidence passages.
8. Construct a prompt containing the question and context.
9. Call the LLM.
10. Return the answer and source references.

## What happens on every user query?

Usually the application embeds the query and searches. It does **not** rebuild the entire document index on every question. Index maintenance belongs to ingestion and database operations.

## Updating a document

If a document changes:
- identify the document using a stable document ID;
- remove or supersede its old chunks;
- extract and chunk the new version;
- generate embeddings for the changed chunks;
- upsert the new vectors and metadata;
- retain version/audit information if required.

For a large corpus, incremental ingestion is preferable to reprocessing every document.

## Components and their responsibilities

| Component | Responsibility |
|---|---|
| Loader | Reads a file or connects to a source |
| Extractor | Converts content into text/structured records |
| Preprocessor | Cleans and normalizes content |
| Chunker | Splits content into retrievable units |
| Embedding model | Converts text to vectors |
| Vector database | Stores vectors, text and metadata |
| Vector index | Makes nearest-neighbor lookup efficient |
| Retriever | Executes the search and returns candidates |
| Reranker | Reorders candidates by query-document relevance |
| Prompt builder | Assembles instructions, question and evidence |
| LLM | Generates the natural-language answer |
| Evaluator / observability | Measures quality and traces behavior |

## Common interview question: explain the end-to-end flow

Start by stating that RAG has an offline ingestion pipeline and an online query pipeline. Explain each in order. Make the distinction between document embeddings created during ingestion and the query embedding created for each question. Finish with reranking, generation, citations and evaluation.
