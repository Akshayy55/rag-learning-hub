# Welcome to the complete RAG Learning Hub

This is the expanded version of the learning material. It is organized like a textbook rather than a short cheat sheet. Read the chapters in order. Every chapter explains **what it is, why it is required, how it works, when to use it, an example, trade-offs and interview language**.

## The complete flow in one picture

```mermaid
flowchart TD
    A[Documents and knowledge sources] --> B[Ingestion and extraction]
    B --> C[Preprocessing and metadata]
    C --> D[Chunking]
    D --> E[Document embeddings]
    E --> F[Store text + vectors + metadata]
    F --> G[Build / maintain vector search index]
    U[User question] --> Q[Query preprocessing]
    Q --> QE[Query embedding]
    QE --> S[Search existing index]
    G --> S
    S --> K[Retrieve Top-K candidates]
    K --> RR[Optional reranking]
    RR --> CXT[Select final context]
    CXT --> P[Construct grounded prompt]
    P --> L[LLM generation]
    L --> O[Answer + source references]
    O --> EV[Evaluation and monitoring]
```

## A crucial mental model

There are two different workflows:

1. **Offline / ingestion workflow:** prepare the documents, create document embeddings, store them and maintain the search index.
2. **Online / query workflow:** embed the user's question, search the already prepared index, retrieve candidates, optionally rerank them and generate the answer.

The user's query is not normally inserted into the document index. It is converted into a query vector and used to search the index.

## Where should you start?

Go to [the learning roadmap](roadmap.md), then read chapters 1–18 in order. The last chapters include the exact follow-up concepts you asked about and interview-ready answers.
