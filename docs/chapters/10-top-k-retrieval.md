# 10. Top-K and retrieval strategies

## What exactly is Top-K?

Top-K is the number of candidate results the retrieval stage asks for or returns.

If `K=5`, the retriever returns up to five candidate chunks that rank highest according to its search method and filters.

Example:

```python
results = collection.query(
    query_embeddings=[query_vector],
    n_results=5
)
```

In a LangChain-style retriever, the same idea may appear as:

```python
retriever = vector_store.as_retriever(
    search_kwargs={"k": 5}
)
```

The exact API varies by framework.

## What happens if K is too small?

Suppose the answer requires three separate passages, but you retrieve only one. The system may miss important evidence. This can reduce recall and make the generated answer incomplete.

## What happens if K is too large?

Suppose you retrieve 30 chunks when only four are relevant:
- irrelevant context can distract the LLM;
- the prompt consumes more tokens;
- latency and cost may increase;
- duplicated passages may crowd out useful evidence.

Therefore, more chunks do not automatically mean a better answer.

## How should K be selected?

Do not select K only by intuition. Build a representative question set and compare values such as 3, 5, 10 and 15. Measure:
- Recall@K and Precision@K;
- MRR or nDCG;
- answer faithfulness and correctness;
- prompt token count;
- latency and cost.

The right value depends on document size, chunking, corpus, retrieval method and model context capacity.

## Top-K vs HNSW search breadth

These are different controls:

- **Top-K:** how many final candidate results the application asks the retriever to return.
- **HNSW search breadth (`ef_search` in implementations that expose it):** how broadly the graph search explores internally while trying to find neighbors.

You may request Top-K=5 while the HNSW algorithm explores a larger internal candidate set. `ef_search` is not simply another name for K.

## Other retrieval strategies

### Similarity search

Find vectors closest to the query vector according to the selected metric. It is the basic dense retrieval approach.

### Metadata-filtered search

Restrict search to records matching allowed metadata, such as document type, version or tenant. Authorization filters must be derived from trusted identity.

### MMR (Maximal Marginal Relevance)

MMR balances relevance to the query with diversity among selected results. It can reduce the chance of returning five nearly identical overlapping chunks.

Use MMR when retrieved results are redundant and you want a broader set of useful passages.

### Hybrid search

Combines dense semantic retrieval with sparse/lexical retrieval such as BM25.

Dense retrieval is useful for paraphrases and semantic similarity. Lexical retrieval is useful for exact terms, product codes, error messages, identifiers and names. Combining them can improve coverage.

### Query expansion / multi-query retrieval

Generate alternate versions of a question, search each, then merge and deduplicate results. Useful when the user's wording differs from the wording in the documents. It adds latency and must avoid changing intent.

### Parent-child retrieval

Search small chunks for precision, then return a larger parent section for context. Useful when the exact matching sentence is too small to answer the question alone.

## Interview answer

"Top-K is the number of candidate chunks returned by the retriever. If K is too low, relevant evidence can be missed; if too high, irrelevant context, token usage and latency increase. I tune K on a representative evaluation set. It is different from HNSW search breadth, which controls how extensively the index explores internally."
