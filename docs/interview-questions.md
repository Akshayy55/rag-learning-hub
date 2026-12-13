# RAG interview questions and detailed answers

Use these answers as a starting point. In an interview, explain the idea first, then give an example from the project you actually built. Do not claim tools, metrics or production features you have not implemented.

## Fundamentals

### 1. What is RAG?
RAG stands for Retrieval-Augmented Generation. It retrieves relevant information from an external knowledge source and supplies it to an LLM as context before generation. This helps answer questions over private or frequently updated documents.

### 2. Why use RAG instead of only an LLM?
A general LLM may not know private company information or the latest document updates. RAG retrieves relevant evidence at query time and can provide citations. It also avoids sending an entire knowledge base in every prompt.

### 3. RAG vs fine-tuning?
RAG supplies external knowledge at inference time. Fine-tuning adapts model behavior using training examples. RAG is useful for changing facts and document collections; fine-tuning is useful for style, task behavior and consistent output patterns. They can be combined.

### 4. Explain the end-to-end RAG pipeline.
Document loading, extraction, preprocessing, chunking, document embeddings, vector storage/indexing, query embedding, retrieval, optional reranking, context construction, LLM generation, citations and evaluation.

## Ingestion and preprocessing

### 5. How do you ingest a PDF?
Validate it, extract text and page metadata using a PDF parser, inspect extraction quality, use OCR if it is scanned, clean the content, chunk it, embed chunks and upsert them into the vector store.

### 6. What if a PDF is scanned?
A scanned PDF may contain images rather than a text layer. Use OCR or document AI, then inspect OCR quality. Tables and technical identifiers may require additional validation.

### 7. Why preprocess?
To remove extraction noise, normalize text and preserve meaningful structure before embedding. Avoid deleting negation, code, IDs, headings, table relationships or page metadata.

### 8. How do you prevent duplicate ingestion?
Use stable document/chunk IDs, content hashes or version-aware IDs, and idempotent upserts. Track per-document status.

## Chunking and embeddings

### 9. Why chunk documents?
A large document vector may blend unrelated topics. Chunks provide more focused retrievable passages and help fit relevant evidence into the model context.

### 10. What is chunk overlap?
Overlap repeats part of one chunk in the next to reduce information loss at boundaries. Excessive overlap creates duplicates, storage cost and repeated context.

### 11. How do you choose chunk size?
Test representative questions using different sizes and overlap values. Compare retrieval recall, precision, answer quality, context size, latency and cost. Preserve document structure.

### 12. What is an embedding?
A dense numerical representation of text. Semantically related text is often close in the embedding space according to a similarity or distance measure.

### 13. Why use the same embedding model?
Document and query vectors must be compatible. If an incompatible model or dimension is introduced, re-embed the corpus into a compatible collection.

### 14. Cosine similarity vs Euclidean distance?
Cosine compares vector direction; Euclidean measures straight-line distance. The database's configured metric determines score interpretation. A returned distance is not automatically a probability.

## Vector databases and indexing

### 15. What does a vector database store?
Typically IDs, text chunks, embeddings and metadata. It supports nearest-neighbor search and often metadata filtering.

### 16. What is indexing in vector search?
An index is a data structure that makes nearest-neighbor search more efficient. It is built or maintained as vectors are inserted, updated or deleted.

### 17. Explain Flat, HNSW, IVF and DiskANN.
Flat compares all vectors and can provide exact results. HNSW navigates a proximity graph. IVF clusters vectors and searches selected clusters. DiskANN is designed for very large vector search using SSD-backed structures.

### 18. Is MySQL indexing the same as vector indexing?
Both help lookup, but MySQL B-Tree indexes support structured key/range access while vector indexes support nearest-neighbor search over embedding vectors.

### 19. Is query embedding the same as indexing?
No. Document indexing prepares and stores document vectors and maintains the search index. Query embedding converts a user's question into a vector for searching that existing index.

## Retrieval, Top-K and reranking

### 20. What is retrieval?
Retrieval finds candidate passages relevant to the user's question, commonly using vector similarity, lexical search or hybrid search.

### 21. What is Top-K?
The number of candidate chunks returned by retrieval. K too small may miss evidence; K too large may add noise, latency and token cost.

### 22. Top-K vs HNSW search breadth?
Top-K is the number of results returned. HNSW search breadth (often `ef_search`) controls internal exploration. They are different controls.

### 23. What is MMR?
Maximal Marginal Relevance balances query relevance with diversity among selected chunks, helping reduce redundant results.

### 24. What is hybrid search?
It combines dense semantic retrieval with sparse or lexical retrieval such as BM25. This can help with both paraphrases and exact identifiers.

### 25. What is reranking?
A second-stage process that scores and reorders retrieved candidates based on query-document relevance.

### 26. Top-K vs reranking?
Top-K determines how many candidates are retrieved. Reranking reorders those candidates and the application may select a smaller final set for the LLM.

### 27. Bi-encoder vs cross-encoder?
A bi-encoder independently encodes queries and documents so document vectors can be precomputed for efficient retrieval. A cross-encoder jointly processes a query-document pair and often gives more detailed relevance scoring, but is more expensive per candidate.

## Generation and evaluation

### 28. How do you reduce hallucination?
Improve retrieval, pass relevant evidence, instruct the model to abstain when evidence is absent, validate citations and evaluate answers. This reduces risk but cannot guarantee zero hallucinations.

### 29. What is a context window?
The token capacity available to a model request. System instructions, conversation history, retrieved passages and generated output consume it.

### 30. How do you evaluate RAG?
Retrieval: Precision@K, Recall@K, MRR and nDCG. Generation: faithfulness, relevance, correctness, completeness and citation correctness. Use labelled representative questions and human review.

### 31. What is faithfulness?
Whether generated claims are supported by the supplied context.

## Reliability and production

### 32. 500 documents; 350 succeed and process crashes. What do you do?
Persist per-file state, use stable IDs and checkpoints, skip completed files, retry transient failures with bounded exponential backoff and reconcile final counts.

### 33. How do you secure enterprise RAG?
Authenticate users, authorize every document retrieval, enforce tenant scope server-side, protect secrets, validate uploads, encrypt data, audit access and treat retrieved text as untrusted.

### 34. What is Langfuse?
An LLM observability platform that can trace prompts, retrieval, model calls, latency, token usage, errors and evaluation results. Sensitive data should be redacted appropriately.

### 35. How do you reduce RAG latency?
Trace each stage first. Then optimize embedding calls, vector search, filters, Top-K, reranking, prompt size, model choice, concurrency and caching where appropriate. Measure before and after.

### 36. When would you use Kubernetes?
When container orchestration, service scaling, rollout, resource management and workload separation justify the operational overhead. It is not required for every prototype.

## Scenario questions

### 37. The correct paragraph exists, but the answer is wrong. How do you debug?
Inspect the raw source, extracted text, chunks, query embedding/model, Top-K results, reranker ordering, final prompt and model output. If the passage never appears in retrieval, fix ingestion or retrieval before changing the generation prompt.

### 38. The system returns the same passage five times.
Inspect chunk overlap and duplicate ingestion. Consider deduplication, MMR or diversity-aware retrieval.

### 39. Exact error codes are not retrieved.
Add lexical/hybrid retrieval such as BM25, preserve identifiers during preprocessing and consider metadata filters.

### 40. A user sees another department's document.
Treat it as a security incident. Enforce authorization before retrieval, derive filters from trusted identity, inspect tenant isolation and audit affected requests. Prompt instructions are not access control.


---

<!-- BEGIN: Full RAG Fundamentals to Production guide -->

# RAG: From Fundamentals to Production

Absolutely. Let's build your RAG knowledge from zero to production level, in a way that prepares you for interviews and helps you create a real-world RAG project that you can demonstrate to an interviewer.

Since you already have exposure to Python, Flask, LangChain, OpenAI embeddings, ChromaDB and semantic chunking, we'll go beyond definitions and understand how every component works, why we use it, when we use it, and how to implement it.
Complete RAG development: zero to production

### Target project


### Enterprise Technical Documentation Assistant

Upload hundreds of PDF documents, ask questions, retrieve relevant information and generate answers with document citations.
medium.com

### What we will build

- PDF, DOCX and TXT ingestion.
- Document preprocessing and cleaning.
- Multiple chunking strategies.
- OpenAI and SentenceTransformer embeddings.
- ChromaDB vector database.
- Semantic and hybrid retrieval.
- Reranking.
- LLM answer generation with citations.
- FastAPI backend.
- LangChain and LangGraph.
- Langfuse monitoring.
- Docker and Kubernetes deployment.

## 1. First understand what RAG actually is

RAG stands for Retrieval-Augmented Generation.

It combines two major capabilities:

## 1. Retrieval: Find relevant information from your documents.


## 2. Generation: Give that information to an LLM so it can generate an answer.


### Why do we need RAG?

Imagine your company has 500 technical documents containing:
- Software architecture.
- API documentation.
- Authentication configurations.
- Troubleshooting guides.
- Internal project specifications.
You ask:

"What is the authentication mechanism used by our application?"

A normal LLM may not know your company's internal implementation.

RAG solves this problem by searching your internal documents and providing relevant content to the LLM.
hashnode.com

### RAG architecture: two separate pipelines

This is extremely important for interviews.

### Pipeline A: Offline ingestion


## 1. Document upload


## 2. Document parsing and preprocessing


## 3. Chunking


## 4. Embedding generation


## 5. Store vectors and metadata in vector DB


### Pipeline B: Online question answering


## 1. User submits a question


## 2. Convert question into an embedding


## 3. Search vector database


## 4. Retrieve relevant chunks


## 5. Rerank retrieved chunks (optional)


## 6. Pass context and question to LLM


## 7. Generate answer with citations

The ingestion pipeline usually runs when documents are uploaded or updated. The retrieval pipeline runs whenever a user asks a question.

## 2. Document ingestion: the first step

Document ingestion means bringing external documents into your RAG system and converting them into a format that can be processed.

### Which document formats can we support?

| Format | Common libraries |
| PDF | PyMuPDF, pypdf |
| DOCX | python-docx |
| TXT | Python file handling |
| CSV | Pandas |
| HTML | BeautifulSoup |
| Markdown | Markdown loaders |
| Scanned PDF | OCR, Tesseract |

### Example project folder


```text
rag-project/
│
├── data/
│   ├── raw/
│   │   ├── architecture.pdf
│   │   ├── api_documentation.pdf
│   │   └── authentication.docx
│   │
│   └── processed/
│
├── ingestion/
│   ├── document_loader.py
│   ├── preprocessing.py
│   ├── chunking.py
│   └── embeddings.py
│
├── vectorstore/
│   └── chroma_db/
│
├── retrieval/
│   ├── retriever.py
│   └── reranker.py
│
├── generation/
│   └── llm.py
│
├── api/
│   └── main.py
│
├── evaluation/
│   └── evaluate.py
│
├── tests/
├── requirements.txt
└── README.md


### How to load a PDF

We can use PyMuPDF.

Install:
pip install pymupdf
Python implementation:
```python
import fitz

def load_pdf(file_path):
    document = fitz.open(file_path)
    pages = []

    for page_number, page in enumerate(document):
        text = page.get_text("text")
        pages.append({
            "page_number": page_number + 1,
            "content": text
        })

    return pages

documents = load_pdf("data/raw/architecture.pdf")

for doc in documents:
    print(doc["page_number"])
    print(doc["content"])
```

### What happens here?

- Open the PDF.
- Read each page.
- Extract text.
- Maintain the page number.
- Store page content separately.
Why maintain page numbers? Because later, when the LLM generates an answer, we want to show the original document and page number as the source.
Interview question: What if a PDF contains images instead of text?
A normal PDF text extractor may return empty text or incomplete content.

In that case, we need OCR (Optical Character Recognition).

Examples:
- Tesseract OCR.
- AWS Textract.
- Azure AI Document Intelligence.
For complex tables, diagrams and scanned technical documentation, use layout-aware document parsing rather than relying only on basic text extraction.

## 3. Document preprocessing

This is one of the most important parts of a production RAG pipeline.

Raw extracted text is rarely ready for embedding.

Consider this extracted text:
Authentication
The application uses PAT
    tokens for authentication.

Page 1
Another document might contain:
The application uses PAT tokens for authentication.
The application uses PAT tokens for authentication.
We need to clean and normalize the content without destroying important technical information.

### Common preprocessing operations

| Operation | Why needed |
| Remove extra whitespace | Improve consistency |
| Remove unwanted headers/footers | Avoid repeated irrelevant chunks |
| Remove duplicate content | Reduce redundant retrieval |
| Normalize encoding | Handle special characters |
| Preserve headings | Maintain semantic structure |
| Preserve tables | Retain technical relationships |
| Preserve metadata | Enable filtering and citations |
| OCR | Extract text from scanned pages |

### Python preprocessing example

```python
import re

def clean_text(text):
    # Normalize whitespace
    text = re.sub(r'\s+', ' ', text)

    # Remove repeated page labels
    text = re.sub(
        r'Page\s+\d+',
        '',
        text,
        flags=re.IGNORECASE
    )

    # Remove unnecessary spaces
    text = text.strip()
    return text
```
Important: Don't blindly remove numbers, special characters, code snippets, API endpoints or error codes.

For example:

HTTP 401, API/v1/auth, PAT_123

These can be extremely important for technical RAG.

### What is metadata?

Metadata is additional information stored alongside document content.

Example:
```python
metadata = {
    "source": "architecture.pdf",
    "page": 5,
    "department": "Engineering",
    "document_type": "Architecture",
    "version": "1.2"
}
```
Why do we need metadata?

Suppose you have 500 documents and the user asks:

"Show me authentication information from the architecture documents."

We can filter by:
```python
{"document_type": "Architecture"}
```
Metadata is also essential for document citations, version management and access control.

## 4. Chunking: the most important RAG design decision

After preprocessing, we need to split documents into smaller pieces called chunks.

Why?

Imagine you have a 100-page PDF. You cannot simply send the entire document to an LLM every time someone asks a question.

There are three problems:

## 1. Context window limitations.


## 2. High token consumption and cost.


## 3. Irrelevant information may distract the LLM.

Chunking solves these problems.
Example
Original document:
Section 1: Authentication

Our application uses Personal Access Tokens
(PAT) for secure authentication.

Section 2: Database

The application uses PostgreSQL
for persistent storage.

Section 3: Deployment

The application is deployed using
Docker and Kubernetes.
After chunking:
Chunk 1: Authentication

Our application uses Personal Access Tokens (PAT) for secure authentication.
Chunk 2: Database

The application uses PostgreSQL for persistent storage.
Chunk 3: Deployment

The application is deployed using Docker and Kubernetes.
Now if someone asks:

"Which authentication mechanism does the application use?"

We only need to retrieve the authentication chunk.

### Types of chunking

This is a very common interview question.

## 1. Fixed-size chunking


Splits text into chunks of a predefined character or token size.

Example: 500 tokens per chunk.

Use when: Documents have relatively uniform structure and you need a simple baseline.

## 2. Recursive character chunking


Tries to split at meaningful separators in a hierarchy, such as paragraphs, lines and sentences.

Use when: Working with PDFs, documentation and general text.

## 3. Semantic chunking


Groups sentences based on semantic similarity. A topic change can indicate a new chunk.

Use when: Documents contain changing topics and preserving meaning is more important than uniform chunk sizes.

## 4. Parent-child chunking


Creates small child chunks for precise retrieval but keeps larger parent sections to provide additional context.

Use when: Technical manuals, large reports and long documents.

## 5. Structure-aware chunking


Splits according to headings, sections, tables and document hierarchy.

Use when: API documentation, engineering specifications and structured manuals.

### What is chunk overlap?

Suppose we have 1,000 characters and use:
- Chunk size = 500 characters
- Overlap = 100 characters

### Illustration of overlapping chunks

Chunk 1: 1–500


Chunk 2: 401–900
Characters 401–500 are shared by both chunks.
Why overlap?

Suppose a sentence starts at the end of chunk 1 and finishes at the beginning of chunk 2. Without overlap, the meaning can be lost.

Overlap preserves some context across boundaries.


### How to select chunk size?

Chunk size	Advantage	Disadvantage
Small	Precise retrieval	Less context
Medium	Balanced retrieval	Requires tuning
Large	More context	More irrelevant content
A reasonable experiment might compare 300, 500 and 800 tokens with different overlap values. These are starting points, not universal best practices.

### Implement recursive chunking with LangChain

Install:
pip install langchain-text-splitters
```python
from langchain_text_splitters import RecursiveCharacterTextSplitter

splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=150,
    separators=["\n\n", "\n", ". ", " ", ""]
)

chunks = splitter.split_text(document_text)

for i, chunk in enumerate(chunks):
    print(f"Chunk {i}:")
    print(chunk)
```
Important: LangChain's default character splitter measures characters, not tokens. If you want token-based limits, configure a tokenizer-aware splitter.
Interview question: Which chunking method would you use for 500 technical documents?
My answer:

"I would first inspect the document structure. For normal technical documentation, I would start with recursive character splitting because it preserves paragraph and sentence boundaries reasonably well. For complex documents, I would consider structure-aware chunking. For documents where topics change frequently, I would evaluate semantic chunking. I would compare the approaches using retrieval recall, precision, answer faithfulness and latency."

## 5. Embeddings: how text becomes numbers

This is the most important concept to understand mathematically in RAG.

An embedding is a numerical vector representation of text.

For example:
Text:
"Python is a programming language."
An embedding model converts this text into a vector.

Illustrative simplified vector:
[0.21, 0.45, -0.18, 0.72, 0.11]
Real embedding models typically generate vectors with hundreds or thousands of dimensions.
Why do we need embeddings?
Consider these two sentences:

## 1. "How can I reset my password?"


## 2. "What is the process for changing login credentials?"

The wording is different, but the meaning is similar.

Keyword search might not recognize their relationship.

Embeddings allow semantic similarity search.
codeforces.com
How does the embedding process work?
Input text

"How do I reset my password?"
Embedding model

OpenAI / SentenceTransformer
Numerical vector

[0.21, 0.45, -0.18, ...]
Vector database

Stores vector + chunk + metadata

### Popular embedding models

| Model | When to consider |
| OpenAI text-embedding-3-small | Cost-effective general-purpose embeddings |
| OpenAI text-embedding-3-large | Higher-dimensional general-purpose embeddings |
| SentenceTransformer all-MiniLM-L6-v2 | Lightweight local embeddings |
| BAAI/bge-large-en-v1.5 | English retrieval applications |
| BAAI/bge-m3 | Multilingual and multi-function retrieval |
| intfloat/e5 models | Retrieval-focused embedding tasks |
Model selection depends on language, domain, accuracy, latency, hardware and cost.

### Implement OpenAI embeddings

pip install openai
```python
from openai import OpenAI
import os

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def generate_embedding(text):
    response = client.embeddings.create(
        model="text-embedding-3-small",
        input=text
    )
    return response.data[0].embedding

vector = generate_embedding("Python is a programming language")
print(len(vector))
print(vector[:5])
```

### Implement local embeddings using SentenceTransformer

pip install sentence-transformers
```python
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")

sentences = [
    "How can I reset my password?",
    "How do I change login credentials?",
    "How to deploy a Kubernetes pod?"
]

embeddings = model.encode(
    sentences,
    normalize_embeddings=True
)

print(embeddings.shape)
```
This model produces 384-dimensional vectors.


### OpenAI vs SentenceTransformer

| OpenAI | SentenceTransformer |
| Hosted API | Can run locally |
| Requires API/network access | Can work offline after downloading model |
| Usage-based cost | Compute and infrastructure cost |
| Provider manages model serving | You manage model/runtime |
| Convenient for managed applications | Useful for private or edge deployments |

### What happens if we change the embedding model?

Very important interview question.

Suppose you indexed 10,000 chunks using model A and then switch to model B.

You cannot safely compare query embeddings from model B against stored vectors from model A.

Why?

Because their vector spaces may be incompatible, even if their dimensions happen to match.

You should re-embed the documents using model B and build a new index or versioned collection.

## 6. Vector databases: where embeddings are stored

Once embeddings are generated, we need somewhere to store them and search them efficiently.

This is where vector databases come in.

A vector database stores:
- Vector embeddings.
- Original text or document references.
- Metadata.
- Document identifiers.

### Popular vector databases

ChromaDB

Easy to start with, Python-friendly, suitable for local development and smaller applications.
FAISS

Efficient similarity search library. You manage persistence and application-level metadata separately.
Pinecone

Managed vector database useful for production applications that need hosted infrastructure.
Weaviate

Vector search with filtering and additional data-model capabilities.
Milvus

Designed for large-scale vector search workloads.
Qdrant

Vector search with payload filtering and retrieval features.

### What does a vector database record look like?

Imagine we have three chunks:
ID	Text	Embedding	Metadata
101	Authentication uses PAT	Vector 1	Page 5
102	PostgreSQL database	Vector 2	Page 10
103	Kubernetes deployment	Vector 3	Page 20
The database stores the association between each vector and its text/metadata.

### What happens during vector search?

User asks:

"How does authentication work?"

The application generates an embedding for the query and compares it against stored embeddings.

The database returns the closest vectors.
techcommunity.microsoft.com

### Similarity calculations

There are three important concepts.


## 1. Cosine similarity


Measures the cosine of the angle between vectors.
\[
\text{Cosine Similarity} =
\frac{A \cdot B}{\|A\|\|B\|}
\]

## 2. Euclidean distance


Measures the straight-line distance between two vectors.
\[
d(A,B)=\sqrt{\sum_i(A_i-B_i)^2}
\]

## 3. Dot product


Measures the sum of pairwise products.
\[
A\cdot B=\sum_i A_iB_i
\]
The best metric depends on the embedding model and its recommended configuration. For normalized vectors, cosine similarity and dot-product rankings are equivalent.

### Implement ChromaDB from scratch

Install:
pip install chromadb openai
```python
import chromadb
from openai import OpenAI

client = OpenAI()

# Create persistent vector database
chroma = chromadb.PersistentClient(path="./chroma_db")

collection = chroma.get_or_create_collection(
    name="technical_documents",
    metadata={"hnsw:space": "cosine"}
)

def create_embedding(text):
    response = client.embeddings.create(
        model="text-embedding-3-small",
        input=text
    )
    return response.data[0].embedding

# Add a document chunk
text = "Authentication uses PAT tokens."
vector = create_embedding(text)

collection.add(
    ids=["chunk_1"],
    documents=[text],
    embeddings=[vector],
    metadatas=[{"page": 5}]
)
```
Notice that we store the original text and metadata as well as the vector.

This is important because the LLM needs the retrieved text, not just the numerical vector.

### When should you use which vector database?

| Scenario | Suggested option |
| Learning and local prototype | ChromaDB |
| Local high-speed similarity search | FAISS |
| Managed cloud service | Pinecone |
| Large distributed vector workloads | Milvus |
| Flexible payload filtering | Qdrant |
| Vector search integrated with broader data platform | Weaviate |
These are starting recommendations, not strict limitations. Benchmark with your actual workload.

## 7. Retrieval: finding the correct information

Now we have:
- Documents.
- Cleaned text.
- Chunks.
- Embeddings.
- Vector database.
The next task is retrieving the relevant chunks when a user asks a question.

### Types of retrieval

Retrieval method	How it works	When to use
Similarity search	Finds nearest vectors	General semantic questions
MMR	Balances relevance and diversity	Avoid repetitive chunks
Metadata filtering	Restricts documents by metadata	Department, version, tenant
Hybrid search	Combines keyword and vector search	Technical documentation
Multi-query retrieval	Searches using alternate questions	Ambiguous queries
Parent-child retrieval	Retrieves small chunks and expands context	Long manuals

### What is top-k?

Top-k determines how many chunks the retriever returns.

For example:
results = collection.query(    query_embeddings=[query_vector],    n_results=5)
This returns up to five matching chunks.

What happens if top-k is too small?

You might miss important information.

What happens if top-k is too large?

You may send irrelevant information to the LLM, increase token cost and reduce answer quality.

The correct value should be evaluated using your test questions.

### What is MMR?

Maximal Marginal Relevance tries to select results that are relevant but also diverse.

Imagine your vector database returns:
- Chunk 1: Authentication overview.
- Chunk 2: Authentication overview (almost identical).
- Chunk 3: Authentication configuration.
- Chunk 4: Database configuration.
A simple similarity search may return many repetitive authentication chunks.

MMR tries to reduce redundancy while maintaining relevance.

### What is hybrid search?

This is especially useful for your technical-documentation project.

Consider the question:

"What does error code AUTH_401 mean?"

Semantic retrieval understands the general meaning, but exact keyword retrieval can be better at finding AUTH_401.

Hybrid search combines:
- Dense search: semantic similarity.
- Sparse search: keyword matching, such as BM25.
staituned.com
The results can be merged using Reciprocal Rank Fusion (RRF).
\[
RRF(d)=\sum_{r\in R}\frac{1}{k_0+\operatorname{rank}_r(d)}
\]
This rewards documents ranked highly by multiple retrieval systems.

## 8. Reranking: improving retrieval quality

Suppose the retriever returns 10 chunks.

Some may be relevant, some partially relevant and some irrelevant.

A reranker evaluates each candidate against the original question and changes their ordering.
Initial retrieval
Chunk

Initial rank
Authentication overview
1
API configuration
2
Token validation
3
Database setup
4
After reranking
Token validation
1
Authentication overview
2
API configuration
3
Database setup
4

### Retriever vs reranker

| Retriever | Reranker |
| Finds candidate documents | Reorders candidates |
| Usually faster | Usually more computationally expensive |
| Often uses vector or keyword search | Often uses cross-encoder models |
| Optimized for broad candidate retrieval | Optimized for query-document relevance |

### Example reranker

You can use a SentenceTransformers cross-encoder:
pip install sentence-transformers
```python
from sentence_transformers import CrossEncoder

reranker = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")

query = "How does authentication work?"
documents = [
    "Application uses PAT tokens.",
    "PostgreSQL stores application data.",
    "Token validation happens at the API layer."
]

pairs = [(query, document) for document in documents]
scores = reranker.predict(pairs)

ranked = sorted(
    zip(documents, scores),
    key=lambda x: x[1],
    reverse=True
)

for document, score in ranked:
    print(score, document)
```
Use a compatible model for your language and domain. A cross-encoder score is a ranking score, not automatically a calibrated probability.

## 9. LLM generation: finally answering the question

Now we have retrieved the relevant chunks.

The next step is sending them to the LLM with the user's question.

Example:

User question:

"How does authentication work?"

Retrieved context:
Document: architecture.pdf
Page: 5

The application uses Personal Access Tokens
for authentication. The token is validated
before access is granted.
We construct a prompt:
You are an enterprise documentation assistant.

Answer only using the provided context.

If the answer is not available, say you
do not know.

Context:
The application uses Personal Access Tokens
for authentication.

Question:
How does authentication work?

Answer:
The LLM generates the response.
Python implementation
```python
from openai import OpenAI

client = OpenAI()

def generate_answer(question, context):
    prompt = f"""
    You are a technical documentation assistant.
    Answer only using the context.
    If information is missing, say
    "I don't have enough information."

    Context:
    {context}

    Question:
    {question}
    """

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        temperature=0,
        messages=[{"role": "user", "content": prompt}]
    )

    return response.choices[0].message.content
```

### What is hallucination and how do we reduce it?

Hallucination means the LLM generates unsupported or fabricated information.

Ways to reduce it:

## 1. Improve retrieval quality.


## 2. Use reranking.


## 3. Limit context to relevant evidence.


## 4. Instruct the LLM to abstain when evidence is insufficient.


## 5. Require citations.


## 6. Evaluate answers against reference evidence.

Remember: prompt engineering alone cannot guarantee hallucination-free answers.

## 10. Complete RAG pipeline: connecting everything

Now let's connect all the concepts into one implementation.

Imagine the user uploads a PDF called architecture.pdf.

### Step-by-step execution

Document ingestion

## 1. Upload PDF


   architecture.pdf

## 2. Extract text


   PyMuPDF extracts page-wise content.

## 3. Preprocess


   Clean unwanted whitespace, preserve headings and metadata.

## 4. Chunk


   Split into 500–1,000-token chunks as an initial experiment.

## 5. Generate embeddings


   OpenAI or SentenceTransformer converts each chunk into a vector.

## 6. Store in ChromaDB


   Save vectors, text, page numbers and document IDs.
Question answering

## 1. Receive user question.


## 2. Generate query embedding.


## 3. Search ChromaDB for top-k chunks.


## 4. Rerank the retrieved chunks.


## 5. Prepare context and source references.


## 6. Send context to the LLM.


## 7. Return answer and citations.


### One important implementation detail

During ingestion, you should not just store text and embeddings.

Each chunk should have a stable identity and metadata.

For example:
```json
{
  "chunk_id": "doc123_page5_chunk2",
  "text": "The application uses PAT tokens...",
  "metadata": {
    "document_id": "doc123",
    "source": "architecture.pdf",
    "page": 5,
    "chunk_index": 2,
    "document_version": "1.0"
  }
}
```
This will help you with:
- Citations.
- Document updates.
- Duplicate detection.
- Filtering.
- Access control.
- Troubleshooting.

## 11. Advanced RAG techniques

Once basic RAG works, you can improve it.
| Technique | Problem it solves |
| Query rewriting | Poorly formulated user questions |
| Query expansion | Vocabulary mismatch |
| Multi-query retrieval | Multiple interpretations of a question |
| Hybrid search | Exact keywords and semantic meaning |
| Reranking | Poor ordering of retrieved chunks |
| Parent-child retrieval | Missing context in small chunks |
| Contextual compression | Too much irrelevant retrieved text |
| Corrective RAG | Weak or insufficient retrieval |
| Graph RAG | Relationships across multiple entities |
| Adaptive RAG | Different retrieval strategies for different questions |

### Example: Query rewriting

User asks:

"How does it authenticate?"

This is ambiguous.

The application can rewrite it into:

"How does the application authenticate users using Personal Access Tokens?"

Then retrieval happens using the improved query.

### Example: Corrective RAG

Suppose the first retrieval returns irrelevant chunks.

Instead of generating an answer immediately:

## 1. Evaluate retrieved results.


## 2. Check whether evidence is sufficient.


## 3. Rewrite the question.


## 4. Retrieve again.


## 5. If evidence remains insufficient, abstain or ask the user to clarify.


### Example: Graph RAG

Suppose your documentation contains:
- Project A uses Service B.
- Service B connects to Database C.
- Database C is maintained by Team D.
A question asks:

"Which team maintains the database used by Project A?"

This requires following relationships across multiple entities.

A knowledge graph can represent those relationships and support multi-hop retrieval.

When to use Graph RAG: When relationships between people, systems, products, projects and entities are important. It is unnecessary complexity for many ordinary document Q&A applications.

## 12. How to evaluate whether your RAG is working

This is where many developers make mistakes.

They build a RAG application, ask five questions and decide that it works.

That is not sufficient for a production system.

You need an evaluation dataset.

Example:
Question	Expected answer	Expected source
How does authentication work?	PAT-based authentication	architecture.pdf
Which database is used?	PostgreSQL	database.pdf
How is the application deployed?	Docker and Kubernetes	deployment.pdf

### Retrieval evaluation metrics


## 1. Precision@K


Of the retrieved chunks, how many are relevant?
\[
Precision@K=\frac{\text{Relevant retrieved chunks}}{K}
\]

## 2. Recall@K


Of all relevant chunks, how many did retrieval find?
\[
Recall@K=\frac{\text{Relevant retrieved chunks}}{\text{All relevant chunks}}
\]

## 3. MRR (Mean Reciprocal Rank)


Measures how highly the first relevant result appears.
\[
MRR=\frac{1}{N}\sum_{i=1}^{N}\frac{1}{rank_i}
\]

### Generation evaluation

| Metric | What it measures |
| Faithfulness | Whether the answer is supported by context |
| Answer relevance | Whether the answer addresses the question |
| Correctness | Whether the answer matches the expected answer |
| Citation accuracy | Whether cited sources support the claims |
| Completeness | Whether important parts of the answer are covered |
You can also explore RAG evaluation frameworks such as Ragas and DeepEval.
Interview question: How would you improve a RAG application with poor accuracy?
A strong answer:

"First, I would identify whether the problem is in retrieval or generation. I would inspect retrieved chunks for a set of representative questions. If the relevant documents are not retrieved, I would experiment with chunking, embeddings, metadata filtering, hybrid search and reranking. If the correct context is retrieved but the answer is incorrect, I would examine prompt construction, context ordering, token limits and model selection. Finally, I would compare the changes using Recall@K, MRR, faithfulness and answer correctness."

## 13. Handling real-world ingestion failures

This is particularly important when your project has hundreds or thousands of documents.

Imagine uploading 500 documents:
- 350 successfully processed.
- 100 failed because of parsing problems.
- 30 failed because of embedding API rate limits.
- 20 failed because of network issues.
What should you do?

You should not restart all 500 documents.

### Recommended architecture

manning.com
Use a job-tracking table.
Document	Status	Reason
Doc 001	COMPLETED	Indexed
Doc 002	FAILED	Corrupted PDF
Doc 003	RETRYING	API timeout
Doc 004	COMPLETED	Indexed
Recommended statuses:
RECEIVED
   ↓
PARSING
   ↓
CHUNKING
   ↓
EMBEDDING
   ↓
INDEXING
   ↓
COMPLETED
If any stage fails:
FAILED → RETRYING → COMPLETED
                 ↘ DEAD LETTER

### Important concepts

- Checkpointing: Save progress after each stage.
- Idempotency: Reprocessing a document must not create duplicate chunks.
- Exponential backoff: Wait progressively longer between retries.
- Dead-letter queue: Isolate repeatedly failing jobs.
- Batch processing: Process embedding requests in manageable groups.
- Reconciliation: Verify that expected chunks and indexed chunks match.
For a large-scale system, use a task queue such as Celery with Redis or a managed queue service.

## 14. Production architecture: what changes when you move beyond a prototype?

Your local RAG application might work perfectly for one user.

But what happens when 1,000 users access it?

You need to think about:
| Area | Production requirement |
| Backend | FastAPI with authentication |
| Ingestion | Asynchronous processing and job tracking |
| Embeddings | Batch requests, retry and rate-limit handling |
| Vector database | Persistent and scalable storage |
| Retrieval | Hybrid search and reranking |
| LLM | Model-serving infrastructure |
| Deployment | Docker and Kubernetes |
| Observability | Langfuse, logs, metrics and tracing |
| Security | RBAC, secrets and tenant isolation |
| Evaluation | Automated RAG evaluation |
| Reliability | Timeouts, retries and fallback |

### Production deployment architecture

cloudoptimo.com

### An important distinction:


Kubernetes does not make your RAG application intelligent or accurate.

It manages the deployment and orchestration of your application components.

The quality of your RAG system still depends on ingestion, retrieval, embeddings, prompts, models and evaluation.

## 15. Where LangChain, LangGraph and Langfuse fit

You should understand the difference between these three.
| Technology | Responsibility |
| LangChain | Building LLM application components and pipelines |
| LangGraph | Orchestrating stateful workflows and agents |
| Langfuse | Tracing, monitoring and evaluating LLM applications |
For example:
- LangChain loads documents, splits text and connects retrievers.
- LangGraph controls the workflow, including retries and conditional routing.
- Langfuse tracks what happened during a request and how well it performed.
A simple RAG pipeline does not require LangGraph. Start with a normal pipeline and introduce graph orchestration when you need branching, retries, state persistence or human approval.

## 18. Our complete project development roadmap

I recommend building this in stages rather than trying to implement everything at once.

### Project progress tracker

0/31 completed
Phase 1 — Basic RAG

0 of 7 completed
[ ] PDF, DOCX and TXT document ingestion
[ ] Text preprocessing and metadata
[ ] Recursive chunking
[ ] OpenAI and SentenceTransformer embeddings
[ ] ChromaDB storage
[ ] Semantic retrieval
[ ] LLM answer generation
Phase 2 — Advanced RAG

0 of 7 completed
[ ] Semantic chunking
[ ] Hybrid search (BM25 + vector)
[ ] MMR retrieval
[ ] Reranking
[ ] Query rewriting
[ ] Parent-child retrieval
[ ] RAG evaluation with Ragas
Phase 3 — Production RAG

0 of 6 completed
[ ] FastAPI backend
[ ] Asynchronous document ingestion
[ ] Retry and checkpoint mechanisms
[ ] Document versioning and deletion
[ ] Authentication and authorization
[ ] Multi-user and tenant isolation
Phase 4 — Agentic RAG

0 of 5 completed
[ ] LangGraph workflow
[ ] Conditional retrieval
[ ] Agent tools
[ ] Human-in-the-loop
[ ] Retry and fallback strategies
Phase 5 — Deployment

0 of 6 completed
[ ] Docker
[ ] Kubernetes
[ ] Model serving with vLLM
[ ] GPU workload management
[ ] Langfuse observability
[ ] CI/CD and security scanning

## 19. What you should be able to explain in your interview

After completing this project, you should be able to answer these questions confidently:

## 1. Explain the complete RAG architecture.


## 2. How do you ingest 500 PDF documents?


## 3. How do you handle scanned PDFs?


## 4. How do you clean and preprocess documents?


## 5. What is chunking and why is overlap required?


## 6. Fixed-size vs recursive vs semantic chunking?


## 7. How do embeddings work mathematically?


## 8. OpenAI embeddings vs SentenceTransformer?


## 9. How does ChromaDB store and retrieve vectors?


## 10. Cosine similarity vs Euclidean distance?


## 11. What is top-k retrieval?


## 12. Similarity search vs MMR?


## 13. What is hybrid search and BM25?


## 14. What is reranking and why is it needed?


## 15. How do you reduce hallucinations?


## 16. How do you evaluate RAG accuracy?


## 17. How do you handle failed document ingestion?


## 18. How do you scale RAG for 1,000 concurrent users?


## 19. How do you deploy RAG on Kubernetes?


## 20. How do you monitor RAG using Langfuse?

Let's start building it together
My recommendation is to start with Phase 1 and understand every line of code, rather than simply running the ZIP file.

One question before we begin:

Which embedding approach do you want to implement first?
Embedding implementation
OpenAI embeddings
SentenceTransformer (local embeddings)
Both — compare them in the same project (recommended)
How should we learn?
Deep dive — concepts, code, mathematics and interview questions
Hands-on first — build the project step by step
Start building Phase 1 
We'll make this a project you can genuinely explain, demonstrate and discuss in a technical interview—not just a collection of copied code.

did you explain indexing why it use where it use what is role and type what is top k
Good question! We discussed embeddings, vector databases and top-k retrieval, but we haven't covered indexing in RAG in sufficient detail. Both indexing and top-k are very important interview topics.

Let's understand them from basics to implementation.

## 1. What is indexing in RAG?

Indexing is the process of organizing document data so that we can search and retrieve relevant information efficiently.

Imagine you have 10,000 documents containing 1 million chunks.

Without an index, when a user asks a question, the system may need to compare the query against every stored vector.

That can become computationally expensive.

An index helps the database find relevant vectors without performing a complete search through every vector for every query.

Simple analogy:

Imagine a physical library.
- Without indexing: You manually inspect every book to find a topic.
- With indexing: You use the library catalogue to identify relevant books quickly.
The catalogue is similar to an index.

## 2. Where does indexing happen in RAG?

Indexing happens during the document ingestion pipeline, after embeddings are generated and before retrieval.
RAG ingestion pipeline
Documents
Preprocessing
Chunking
Embedding generation
INDEXING

Organize and index vectors for efficient search
Vector database ready for retrieval
There are two important operations:

## 1. Store vectors, text and metadata.


## 2. Build or update a search index that enables efficient retrieval.

Some vector databases build or update their indexes automatically when you insert data. You may not have to create the index manually.

## 3. Types of indexing

There are different indexing techniques depending on the search system.
A. Flat index (brute-force search)
This is the simplest approach.

The system compares the query vector against every stored vector and calculates similarity or distance.

Example:

You have 5 vectors:
Vector 1
Vector 2
Vector 3
Vector 4
Vector 5
Your query is compared against all five.
medium.com
Advantages:
- Exact nearest-neighbor results.
- Simple to implement.
- No complex index construction.
Disadvantages:
- Search becomes expensive as the dataset grows.
- Can be slow for millions of vectors.
When to use: Small datasets, benchmarking and situations where exact nearest-neighbor search is important.
B. HNSW indexing (Hierarchical Navigable Small World)
Important for interviews
HNSW is a popular Approximate Nearest Neighbor (ANN) indexing algorithm.

It creates a graph of connections between vectors.

Instead of comparing the query against every vector, the algorithm navigates through the graph to find nearby candidates.
Imagine these connections:
Layer 2:       A -------- D

Layer 1:    A --- B --- D --- E

Layer 0:  A-B-C-D-E-F-G-H-I
The search starts at a higher layer, navigates towards promising regions and moves down to more detailed layers.

Advantages:
- Fast nearest-neighbor search.
- Good retrieval quality.
- Suitable for large vector collections.
Disadvantages:
- Requires memory.
- Index construction takes resources.
- Results are approximate rather than guaranteed exact.
When to use: Large-scale semantic search and production RAG systems where low retrieval latency matters.

ChromaDB commonly uses HNSW for its persistent vector collections.
C. IVF indexing (Inverted File Index)
IVF divides the vector space into clusters.

For example:
Cluster 1:
Vector 1, Vector 2, Vector 3

Cluster 2:
Vector 4, Vector 5, Vector 6

Cluster 3:
Vector 7, Vector 8, Vector 9
When a query comes in, the system identifies the most promising clusters and searches within them.
velodb.io
Advantages:
- Reduces the number of vectors searched.
- Useful for very large collections.
- Can offer good speed and memory trade-offs.
Disadvantages:
- May miss relevant vectors if the right clusters aren't searched.
- Requires training or configuration of the clustering structure.
When to use: Large vector datasets where you want to control the trade-off between search speed and recall.
D. DiskANN indexing
DiskANN is designed to support large-scale approximate nearest-neighbor search with storage-efficient graph-based indexing, including SSD-backed approaches.

When to use: When the dataset is very large and keeping the entire search structure in RAM is expensive.

### Indexing comparison

Index	Search method	Typical use
Flat	Compare all vectors	Small datasets, exact search
HNSW	Graph traversal	General production vector search
IVF	Cluster-based search	Large datasets
DiskANN	Disk-backed ANN graph	Very large datasets
Important distinction: BM25 inverted indexes and vector indexes are not the same thing. BM25 uses a lexical index based on terms; HNSW and IVF are vector-search indexing methods.

## 4. How do you implement indexing in ChromaDB?

Let's use the project we are building.
```python
import chromadb

client = chromadb.PersistentClient(path="./chroma_db")

collection = client.get_or_create_collection(
    name="engineering_docs",
    metadata={"hnsw:space": "cosine"}
)
```
When you add vectors:
```python
collection.add(
    ids=["chunk_1", "chunk_2"],
    documents=[
        "Authentication uses PAT tokens.",
        "Application uses PostgreSQL."
    ],
    embeddings=[embedding_1, embedding_2],
    metadatas=[
        {"page": 1},
        {"page": 2}
    ]
)
```
ChromaDB manages the underlying indexing process.

You can also configure HNSW parameters when creating a collection.

For example:
```python
collection = client.create_collection(
    name="engineering_docs",
    metadata={
        "hnsw:space": "cosine",
        "hnsw:M": 16,
        "hnsw:construction_ef": 100,
        "hnsw:search_ef": 50
    }
)
```
These are example settings, not universal optimal values.
- M: Controls graph connectivity.
- construction_ef: Controls the breadth of search during index construction.
- search_ef: Controls search breadth at query time.
Generally, increasing search breadth can improve recall but also increase latency.

## 5. What is Top-K in RAG?

Top-K means the number of most relevant chunks that the retriever returns for a user query.

For example:

Suppose a user asks:

"How does authentication work?"

Your vector database contains 1,000 chunks.

You configure:
top_k = 5
The retriever returns the five nearest matching chunks.
linkedin.com
These five chunks are passed to the next stage, which may be a reranker or directly to the LLM.
Example
Suppose retrieval produces:
Chunk	Content	Similarity
1	Authentication uses PAT	0.95
2	Token validation	0.92
3	API authentication	0.89
4	Access permissions	0.85
5	Security configuration	0.81
6	Database configuration	0.60
7	Deployment configuration	0.42
If top-k = 3, the system returns chunks 1, 2 and 3.

If top-k = 5, it returns chunks 1 through 5.

These scores are illustrative; actual similarity or distance values depend on the metric and database.

## 6. How do you configure Top-K?

In ChromaDB:
```python
results = collection.query(
    query_embeddings=[query_embedding],
    n_results=5
)
```
Here:

n_results=5 means retrieve up to five nearest results.

In LangChain:
```python
retriever = vectorstore.as_retriever(
    search_type="similarity",
    search_kwargs={"k": 5}
)
```

## 7. What happens if Top-K is too high or too low?

Top-K = 2
Potentially too low
Only two chunks retrieved.

Risk: Important information may be missed, reducing recall.
Top-K = 5
Example starting point
Five chunks retrieved.

Often a reasonable starting experiment, depending on your dataset.
Top-K = 20
Potentially too high
Twenty chunks retrieved.

Risk: More irrelevant context, higher token usage, latency and potential distraction for the LLM.
There is no universally correct top-k. You need to experiment using an evaluation dataset.

## 8. Top-K versus Top-P: don't confuse them!

This is a very common interview question.
| Top-K | Top-P |
| Used in retrieval and also in some LLM decoding configurations | Used in LLM decoding |
| Selects K retrieved chunks in RAG | Selects a probability-based candidate token set |
| Controls number of retrieved results | Controls token sampling |
| Example: retrieve 5 chunks | Example: nucleus sampling with p = 0.9 |
There is also a third parameter called LLM top-k, which limits next-token sampling to the K most probable tokens.

So remember:
- RAG top-k = number of retrieved chunks.
- LLM top-k = number of candidate next tokens.
- LLM top-p = cumulative probability threshold for next-token sampling.

## 9. Top-K versus HNSW search_ef

This is a more advanced interview question.

They are different parameters.
| Parameter | Meaning |
| Top-K | Number of final results returned |
| HNSW search_ef | Breadth of candidate exploration during graph search |
Example:
top_k = 5search_ef = 50
The index searches through a broader candidate space to find good nearest neighbors, but the final response contains only five results.

Increasing search_ef can improve retrieval recall, but usually increases search work and latency.

## 10. How does indexing improve RAG performance?

Let's take an example with 1 million vectors.
Without an ANN index
1,000,000
Vectors potentially compared in an exhaustive search
With an ANN index
Candidate search
Navigates the index to find promising candidates instead of exhaustively scanning every vector.

The actual number of visited vectors depends on the index, settings and data distribution.
Indexing helps improve:
- Search latency.
- Scalability.
- Query efficiency.
However, indexing does not automatically improve answer accuracy. An overly aggressive approximate search can miss relevant chunks, so evaluate recall and latency together.

## 11. Interview questions and answers

Q1. What is indexing in RAG?

Indexing organizes document embeddings and associated data into a searchable structure, allowing efficient retrieval of relevant chunks without scanning the entire dataset for every query.

Q2. Why do we need indexing?

When the number of document chunks increases, exhaustive similarity comparison becomes expensive. Indexing improves search efficiency and helps scale retrieval.

Q3. What are the types of vector indexing?

Flat, HNSW, IVF and DiskANN are important approaches. Flat provides exact search, while HNSW, IVF and DiskANN support approximate nearest-neighbor search with different trade-offs.

Q4. Which indexing algorithm have you used with ChromaDB?

A suitable answer:

"I have worked with ChromaDB as the vector store. ChromaDB uses HNSW-based approximate nearest-neighbor indexing for vector search in its standard configuration. It manages the index internally, while I configure the collection and retrieval parameters."

Q5. What is top-k?

Top-k defines how many of the most relevant document chunks are returned from the retrieval system for a query.

Q6. How do you select top-k?

"I start with a baseline such as five chunks, evaluate retrieval recall and answer quality, and experiment with different values. I also consider the context window, latency and token cost."

Q7. Does increasing top-k always improve accuracy?

No. It can improve recall but can also introduce irrelevant context, increase cost and potentially reduce answer quality.

Q8. What is the difference between indexing and embedding?

Embedding converts text into numerical vectors. Indexing organizes those vectors so they can be searched efficiently.

Q9. Does ChromaDB automatically create an index?

Yes. In its standard vector collection configuration, ChromaDB manages HNSW indexing internally. You do not normally need to build the graph manually.

Q10. What is the difference between ANN and KNN?

KNN refers to finding the nearest neighbors. ANN refers to methods that find approximately nearest neighbors faster, usually trading some exactness for efficiency.

## 12. Test your understanding


### RAG knowledge check

0/5 answered

## 1. What is the primary purpose of indexing in RAG?

Generate embeddings
Improve search efficiency
Generate LLM responses
Clean documents

## 2. Which indexing algorithm uses a hierarchical graph?

BM25
IVF
HNSW
Flat

## 3. If top-k = 5, what does that mean?

Five embeddings are generated
Five chunks are retrieved
Five documents are uploaded
Five LLM tokens are generated

## 4. What can happen if top-k is excessively high?

Embeddings become invalid
The vector DB is deleted
More irrelevant context and token cost
The index disappears

## 5. What is the difference between embedding and indexing?

They are identical
Embedding converts text into vectors; indexing organizes vectors for search
Indexing generates text
Embedding stores documents
For the implementation, use ChromaDB with HNSW indexing as a starting point. Begin with top-k = 5, then compare top-k values of 3, 5, 10 and 15 using a fixed evaluation dataset. Measure Recall@K, MRR, answer faithfulness and latency. This will give you a practical experiment to discuss in interviews.


<!-- END: Full RAG Fundamentals to Production guide -->
