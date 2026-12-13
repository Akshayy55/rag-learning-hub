# Glossary

| Term | Meaning |
|---|---|
| RAG | Retrieval-Augmented Generation |
| Ingestion | Bringing source documents/data into a knowledge base |
| Loader | Component that reads a source |
| Extraction | Converting file/source contents into text or structured data |
| OCR | Optical Character Recognition |
| Preprocessing | Cleaning and normalizing extracted content |
| Metadata | Information describing a document/chunk |
| Chunk | Smaller passage split from a source document |
| Chunk overlap | Repeated text between neighboring chunks |
| Embedding | Numerical vector representation of text |
| Vector database | Stores embeddings and supports vector search |
| Index | Search structure that makes lookup more efficient |
| Flat | Exact search by comparing all vectors |
| HNSW | Hierarchical Navigable Small World graph approach |
| IVF | Inverted File Index; cluster-based vector search |
| DiskANN | SSD-oriented approximate nearest-neighbor search approach |
| ANN | Approximate Nearest Neighbor |
| Query embedding | Vector representation of a user's question |
| Retriever | Application component that fetches relevant documents |
| Retrieval | Finding candidate evidence passages |
| Top-K | Number of candidates returned by retrieval |
| `ef_search` | HNSW search exploration breadth parameter in implementations that expose it |
| Reranker | Model/method that scores and reorders candidates |
| Bi-encoder | Encodes query and document independently |
| Cross-encoder | Jointly scores a query-document pair |
| BM25 | Lexical ranking method based on term matching |
| Hybrid search | Combines lexical and vector retrieval |
| MMR | Maximal Marginal Relevance; relevance plus diversity |
| Precision@K | Fraction of Top-K results that are relevant |
| Recall@K | Fraction of all relevant results found in Top-K |
| MRR | Mean Reciprocal Rank |
| Faithfulness | Whether answer claims are supported by context |
| Grounding | Supporting generated claims with supplied evidence |
| Context window | Model input/output token capacity |
| Prompt injection | Malicious instructions embedded in input or retrieved content |
| Idempotency | Repeating an operation does not create unintended duplicate effects |
| Observability | Understanding behavior through traces, metrics and logs |
