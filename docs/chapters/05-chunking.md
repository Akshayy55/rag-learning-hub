# 05. Chunking: how to split documents correctly

Chunking divides a long document into smaller passages. These passages are embedded and retrieved independently or as part of a hierarchy.

## Why not embed an entire document as one vector?

Imagine a 100-page technical manual containing installation, authentication, troubleshooting and deployment. One vector for the whole manual blends many topics. When a user asks about authentication, the whole document vector may not represent that specific section well.

Chunks make retrieval more focused.

## Chunk size

Chunk size is the target length of a chunk. It may be measured in characters, words or tokens depending on the implementation.

- Small chunks: focused and precise, but may lose surrounding explanation.
- Large chunks: retain context, but may combine unrelated topics and consume more prompt tokens.

There is no universal best size. A common experiment is to compare several sizes (for example 300, 500 and 800 tokens) against a representative evaluation set.

## Overlap

Overlap repeats some text between neighboring chunks so that a sentence or idea near a boundary is not split away from its context.

Example: chunk size 1,000 characters, overlap 150 characters.

```text
Chunk 1: characters 0–999
Chunk 2: characters 850–1849
Chunk 3: characters 1700–2699
```

If overlap is too low, boundary context may be lost. If overlap is too high, storage and retrieval contain many repeated passages.

## Types of chunking

### 1. Fixed-size chunking

Split every N characters or tokens.

**Use when:** you need a simple baseline or documents have fairly uniform prose.

**Limitation:** may cut sentences, tables or code blocks.

### 2. Recursive character chunking

Try separators in order, such as paragraphs, newlines, spaces and finally characters, to keep meaningful boundaries where possible.

**Use when:** general text documents have paragraphs and headings.

### 3. Sentence-based chunking

Split at sentence boundaries and group sentences until a target size is reached.

**Use when:** preserving complete sentences is important.

### 4. Structure-aware chunking

Split according to document structure: headings, sections, pages, table rows, functions, classes or code blocks.

**Use when:** technical manuals, policies, source code and structured documents.

### 5. Semantic chunking

Use semantic similarity or topic shifts to decide where one chunk should end and another begin.

**Use when:** documents contain changing topics and fixed boundaries frequently split concepts.

**Trade-off:** often more computationally expensive and needs tuning.

### 6. Parent-child chunking

Create smaller child chunks for precise retrieval, but retain a larger parent section. Search the child chunks and return the parent or a wider context window to the LLM.

**Use when:** small passages match questions well, but the answer needs surrounding explanation.

## Simple character-based implementation

```python
def split_text(text, chunk_size=1000, overlap=150):
    if chunk_size <= overlap:
        raise ValueError("chunk_size must be greater than overlap")

    chunks = []
    start = 0

    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunks.append(text[start:end].strip())

        if end == len(text):
            break

        start = end - overlap

    return [chunk for chunk in chunks if chunk]
```

This is deliberately simple. It is character-based, not token-aware, recursive or semantic. A production chunker should respect structure and model token limits.

## How to select chunk size and overlap

1. Collect representative questions.
2. Identify the exact passages that answer them.
3. Generate chunks using multiple sizes and overlap settings.
4. Run retrieval for each configuration.
5. Measure Recall@K, Precision@K or MRR.
6. Inspect whether the retrieved passage contains enough context.
7. Compare answer faithfulness, latency and token cost.

## Common mistakes

- Choosing a chunk size because a blog says it is best.
- Splitting tables or code in the middle.
- Losing section titles.
- Using excessive overlap and retrieving duplicates.
- Making chunks too small to explain a concept.
- Ignoring the embedding model's input token limit.

## Interview answer

"Chunking breaks long documents into smaller semantic or structural units so the retriever can find focused evidence. I choose chunking based on document structure and evaluate different sizes and overlap values using representative questions, retrieval metrics and answer quality."
