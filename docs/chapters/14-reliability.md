# 14. Reliable ingestion: retries, failures, resuming and updates

Imagine you need to ingest 500 documents. The process succeeds for 350 files and then the machine crashes. A robust system should not start from zero and duplicate the first 350 files.

## Track each document separately

Store:
- stable document ID;
- source and version;
- status;
- processing stage;
- chunk count;
- embedding/write status;
- retry count;
- last error;
- updated timestamp.

## Example state machine

```mermaid
stateDiagram-v2
    [*] --> Queued
    Queued --> Processing
    Processing --> Completed
    Processing --> RetryableFailure
    RetryableFailure --> Processing
    RetryableFailure --> DeadLetter
    Processing --> PermanentFailure
```

## Idempotency

An operation is idempotent if repeating it does not create unintended duplicate effects.

For ingestion:
- use stable document and chunk IDs;
- use upsert or replace semantics;
- track the document version;
- avoid creating a fresh random ID for every retry.

## Retry strategy

Retry transient failures such as timeouts, temporary rate limits or service unavailability. Do not retry permanent failures such as unsupported file type forever.

Use bounded exponential backoff, ideally with jitter:

```python
import random
import time

def retry_delay(attempt, base=1.0, maximum=30.0):
    delay = min(maximum, base * (2 ** attempt))
    return delay + random.uniform(0, 0.5 * delay)
```

The retry policy should also respect provider retry guidance and rate limits.

## Resume scenario: 350 of 500 succeeded

1. Persist each file's status.
2. On restart, load the ingestion job state.
3. Skip files already completed for the same version.
4. Retry only retryable failures.
5. Route repeated failures to a dead-letter queue or manual review.
6. Reconcile expected, completed, failed and pending counts.

## Updating and deleting documents

When a document changes, identify its old chunks and remove or supersede them before or while writing the new version. When a document is deleted, remove its vectors and metadata according to retention policy. Consider audit and rollback requirements.

## Interview answer

"I track ingestion state per document, use stable IDs and idempotent upserts, and checkpoint successful processing. After a crash I resume only pending or retryable failed documents. I use bounded exponential backoff for transient failures and reconcile the final counts."
