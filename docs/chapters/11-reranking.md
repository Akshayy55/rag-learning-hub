# 11. Reranking: why retrieve first and rank again?

Reranking is an optional second-stage ranking step. First-stage retrieval quickly finds a candidate set. A reranker then evaluates the relationship between the query and each candidate more carefully and changes their order.

## Why do we need reranking?

A vector similarity model is designed to make search efficient across a large collection. It may retrieve semantically related passages that are not the best answer to the exact question.

A reranker can compare the full query and candidate passage together and produce a more focused relevance score.

## Flow example

```mermaid
flowchart TD
    A[User question] --> B[Vector / hybrid retrieval]
    B --> C[Top 20 candidate chunks]
    C --> D[Cross-encoder reranker]
    D --> E[Reordered candidates]
    E --> F[Select best 5]
    F --> G[LLM context]
```

The values 20 and 5 are illustrative, not universal recommendations.

## Bi-encoder vs cross-encoder

### Bi-encoder

A bi-encoder encodes the query and document independently:
- document vectors can be precomputed during ingestion;
- the query is embedded at query time;
- vector similarity supports fast large-scale retrieval.

### Cross-encoder

A cross-encoder receives the query and document together and predicts a relevance score for that pair:
- it can model detailed interactions between query words and document words;
- it is generally more expensive because each query-document pair must be scored;
- it is therefore commonly applied to a smaller candidate set.

## Top-K vs reranking — the key difference

**Top-K is a retrieval quantity. Reranking is a ranking operation.**

Example:
1. Search the vector index and retrieve Top-K = 20 candidates.
2. Send those 20 query-document pairs to a reranker.
3. Reranker scores and reorders them.
4. Select the best 5 for the final LLM context.

So the reranker does not mean "retrieve Top-K". It improves the ordering of candidates already retrieved. The application may choose a smaller final number after reranking.

## Does reranking always help?

No. It adds compute and latency. If first-stage retrieval fails to include the correct passage, reranking cannot rank a missing passage. It can only reorder the candidates it receives.

Evaluate whether the quality improvement justifies the added cost.

## Interview answer

"First-stage retrieval uses vector or hybrid search to retrieve a candidate set, for example 20 chunks. A reranker then scores each query-document pair and reorders those candidates. We may pass the best five to the LLM. Top-K controls the number retrieved; reranking improves the order and selection of that candidate set."
