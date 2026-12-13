# 01. RAG from zero: what problem does it solve?

## First understand the limitation of an LLM

A Large Language Model generates text based on patterns learned during training and the information supplied in its current context. It does not automatically know the latest version of your company's internal policy, a private engineering document, a newly uploaded PDF, or the exact content of your own code repository.

Imagine a company has 2,000 internal documents. An employee asks:

> What is the process to request access to the vehicle testing environment?

A general LLM may produce a plausible answer, but it may not know the company's actual procedure. It could guess. This is where RAG is useful.

## What is Retrieval-Augmented Generation?

RAG means **Retrieval-Augmented Generation**.

- **Retrieval:** search an external knowledge source and find passages relevant to the question.
- **Augmented:** add those passages to the input context supplied to the LLM.
- **Generation:** ask the LLM to formulate an answer using the question and retrieved evidence.

In simple terms, instead of asking the LLM to answer only from its learned knowledge, the application first finds relevant information and gives it to the model.

## Simple example

Suppose the source document contains:

```text
To request access, open the internal Service Portal.
Choose Engineering Tools > Vehicle Testing.
Select the required environment and submit the manager approval.
```

Question:

```text
How do I request access to vehicle testing?
```

The retrieval system finds the relevant paragraph. The application passes that paragraph to the LLM. The LLM then explains the steps and can cite the source document.

## Why not just upload the entire document to the LLM?

There may be thousands of documents and millions of words. Sending everything for every question is inefficient or impossible because:
- the model has a finite context window;
- input tokens cost money and increase latency;
- most of the document is irrelevant to a particular question;
- large contexts can contain distracting or conflicting information.

RAG retrieves only a smaller set of likely relevant passages.

## RAG vs fine-tuning

| Dimension | RAG | Fine-tuning |
|---|---|---|
| Main purpose | Give the model external knowledge at query time | Adapt model behavior using training examples |
| Knowledge update | Re-ingest or update documents | May require another training run |
| Private documents | Common use case | Not usually the best way to inject frequently changing facts |
| Style / format | Can influence through prompts and examples | Can teach consistent patterns and task behavior |
| Infrastructure | Retrieval store and orchestration | Training data, compute and model lifecycle |
| Typical use | Company knowledge assistant | Domain-specific style, classification or response behavior |

They are not mutually exclusive. A fine-tuned model can also use RAG.

## When should you use RAG?

Use RAG when:
- answers must reference a collection of private or external documents;
- information changes more often than model weights should be updated;
- source citations and traceability matter;
- users ask natural-language questions over manuals, policies, reports, tickets or code.

Do not force RAG into every problem. A deterministic SQL query, search API, business rules engine or normal application endpoint may be better for structured transactions or exact calculations.

## Does RAG eliminate hallucination?

No. RAG can reduce unsupported answers by supplying evidence, but it does not guarantee correctness. Retrieval may find the wrong chunk, the document may be outdated, the prompt may be unclear, or the model may misinterpret the context. Evaluation and validation are essential.

## Interview-ready answer

"RAG is an architecture that combines information retrieval with LLM generation. During ingestion, we extract and preprocess documents, split them into chunks, generate embeddings and store them in a vector database. At query time, we embed the user's question, retrieve relevant chunks, optionally rerank them, and pass the selected context to the LLM. This grounds the answer in external knowledge without retraining the LLM whenever the documents change."
