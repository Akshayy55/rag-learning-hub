# 13. RAG evaluation: how do we know it works?

A RAG system has at least two quality problems to measure:
1. Did retrieval find the right evidence?
2. Did generation use that evidence correctly?

A fluent answer can still be wrong. Therefore, evaluating only the final response is not enough.

## Retrieval metrics

### Precision@K

Of the K chunks retrieved, what fraction are relevant?

\[
Precision@K = \frac{\text{relevant retrieved chunks}}{K}
\]

High precision means fewer irrelevant candidates.

### Recall@K

Of all known relevant chunks, what fraction appeared in the Top-K?

\[
Recall@K = \frac{\text{relevant retrieved chunks}}{\text{all relevant chunks}}
\]

High recall means fewer relevant passages are missed.

### MRR (Mean Reciprocal Rank)

MRR rewards the system when the first relevant result appears near the top. If the first relevant item is ranked at position 1, reciprocal rank is 1; at position 2 it is 1/2.

### nDCG

Normalized Discounted Cumulative Gain evaluates ranking quality, including graded relevance and the position of results.

## Answer-generation metrics

- **Faithfulness:** are answer claims supported by retrieved context?
- **Answer relevance:** does the response answer the actual question?
- **Correctness:** does it match a trusted expected answer?
- **Citation correctness:** do citations point to sources that support the claim?
- **Completeness:** are key facts missing?
- **Refusal/abstention quality:** does the system say "not found" when evidence is absent?

Frameworks such as Ragas and DeepEval can assist with evaluation, but their scores depend on the dataset, judge model and metric configuration. Human review remains important.

## Build a test dataset

Create representative questions and label:
- the expected answer or key facts;
- relevant document IDs/chunk IDs;
- expected citations;
- whether the answer should be unavailable;
- question category and difficulty.

Include:
- simple factual questions;
- paraphrased questions;
- exact identifiers and error codes;
- multi-part questions;
- questions requiring multiple passages;
- ambiguous questions;
- unanswerable questions;
- conflicting or outdated document cases.

## Tune one variable at a time

Possible variables:
- chunk size and overlap;
- embedding model;
- similarity metric;
- index settings;
- Top-K;
- metadata filters;
- hybrid retrieval;
- MMR;
- reranker;
- prompt;
- LLM.

Record retrieval metrics, answer quality, latency, token usage and cost for every experiment.

## Interview answer

"I evaluate retrieval and generation separately. For retrieval I use Recall@K, Precision@K, MRR and nDCG against labelled relevant chunks. For generation I evaluate faithfulness, relevance, correctness and citation accuracy. I use representative questions and inspect failures instead of relying on one aggregate score."
