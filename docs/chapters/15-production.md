# 15. Production RAG: architecture, security, monitoring and scaling

A demo that answers a question from one PDF is not the same as an enterprise RAG system. Production design must address security, reliability, observability, throughput, cost and operations.

## Reference architecture

```mermaid
flowchart TB
    U[User / Client] --> GW[API Gateway]
    GW --> AUTH[Authentication]
    AUTH --> ACL[Authorization and tenant scope]
    ACL --> ORCH[Query orchestration]
    ORCH --> QEMB[Query embedding]
    QEMB --> RET[Vector / hybrid retrieval]
    RET --> RR[Optional reranking]
    RR --> PROMPT[Context and prompt builder]
    PROMPT --> LLM[LLM provider / model server]
    LLM --> RESP[Answer and citation validation]
    RESP --> U

    SRC[Document sources] --> ING[Ingestion API]
    ING --> QUEUE[Job queue]
    QUEUE --> WORKER[Ingestion workers]
    WORKER --> EXTRACT[Extract / OCR / preprocess]
    EXTRACT --> CHUNK[Chunk and embed]
    CHUNK --> VDB[(Vector database)]
    RET <--> VDB

    ORCH --> OBS[Tracing, metrics and logs]
    WORKER --> OBS
    LLM --> OBS
```

## Security

### Authentication and authorization

Authentication establishes who the user is. Authorization determines which documents and actions they can access. Enforce document permissions before retrieval and at every relevant data boundary.

### Tenant isolation

For multi-tenant systems, ensure one tenant cannot retrieve another tenant's chunks. Derive tenant scope from trusted identity/session claims on the server. Never rely on a filter supplied freely by the user.

### Secrets

Store API keys and credentials in a secret manager or protected environment configuration. Never hardcode secrets or commit `.env` files.

### Upload safety

Validate file type and size, use generated storage names, scan files where appropriate, protect against path traversal and avoid executing uploaded content.

### Prompt injection

Treat retrieved documents and user input as untrusted. Prompt instructions are helpful, but sensitive tool calls and data access must be enforced by deterministic application authorization.

### Logging and privacy

Do not log API keys, credentials or unnecessary sensitive document content. Apply retention controls and redact telemetry where appropriate.

## Observability with Langfuse

LLM observability can trace:
- user request and query rewrite;
- embedding call;
- retrieval filters and chunk IDs;
- reranking inputs and scores;
- prompt and model call;
- latency, token usage and cost;
- exceptions and retries;
- evaluation results.

Langfuse is one platform that can help trace and evaluate LLM applications. Protect sensitive content before exporting traces.

## Scaling and deployment

- Separate online query APIs from slower ingestion workers.
- Use a job queue for long-running ingestion.
- Scale workers independently from query services.
- Apply concurrency and rate limits.
- Cache safe, repeatable operations where appropriate.
- Monitor vector DB latency and resource usage.
- Use Docker for packaging.
- Use Kubernetes when orchestration, scaling, rollout and workload management justify its operational complexity.
- For AI workloads, consider GPU scheduling, model-serving resources, autoscaling and resource limits.

## Edge AI

Edge deployment runs models closer to devices or local systems. Consider smaller/quantized models, memory/compute limits, offline behavior, secure updates, telemetry and synchronization. RAG on edge may use a local document store and local embedding/generation models, or a hybrid design with cloud retrieval.

## Production readiness checklist

- [ ] Authentication and per-document authorization
- [ ] Tenant isolation tested
- [ ] Secrets managed safely
- [ ] Upload validation and limits
- [ ] Ingestion retries and checkpoints
- [ ] Stable IDs and versioning
- [ ] Backups and restore tests
- [ ] Evaluation dataset and regression tests
- [ ] Traces, metrics and alerts
- [ ] Latency, cost and token monitoring
- [ ] Prompt-injection and data-leakage tests
- [ ] Deployment and rollback plan
