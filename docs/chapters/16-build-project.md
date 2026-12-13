# 16. Build the GitHub RAG project from scratch

The repository includes a small working baseline. This chapter explains the implementation path so you understand what each file is responsible for.

## Project structure

```text
rag-learning-hub/
├── docs/                       # MkDocs learning book
├── rag_app/
│   ├── config.py               # Environment configuration
│   ├── loaders.py              # PDF/DOCX/TXT/MD extraction
│   ├── chunking.py             # Cleaning and simple chunking
│   ├── embeddings.py           # OpenAI embedding calls
│   ├── vector_store.py         # Persistent Chroma collection
│   ├── ingestion.py            # End-to-end ingestion
│   ├── rag.py                  # Query, retrieval and generation
│   └── main.py                 # FastAPI endpoints
├── data/
│   ├── uploads/
│   └── chroma/
├── .env.example
├── requirements-app.txt
├── requirements-docs.txt
└── README.md
```

## Step 1: configuration

`config.py` reads model names, vector DB path, collection name, chunk size, overlap and Top-K from environment variables. This avoids scattering configuration values across code.

## Step 2: loading

`loaders.py` extracts text from PDF, DOCX, TXT and Markdown. It returns records containing text and metadata. For PDF it preserves page numbers. Scanned PDFs require OCR, which this baseline does not implement.

## Step 3: cleaning and chunking

`chunking.py` removes simple extraction noise and splits text into overlapping chunks. This is an educational character-based implementation. For stronger retrieval, replace it with a recursive, token-aware or structure-aware splitter and preserve section hierarchy.

## Step 4: embeddings

`embeddings.py` calls the configured embedding API. It embeds document chunks during ingestion and user questions during query time. Use the same compatible embedding model for both.

## Step 5: vector storage

`vector_store.py` creates a persistent Chroma collection. Chroma stores IDs, text, metadata and embeddings, and maintains its configured vector search index.

## Step 6: ingestion

`ingestion.py`:
1. extracts records;
2. chunks each record;
3. creates metadata for each chunk;
4. derives stable chunk IDs;
5. embeds the chunks;
6. upserts the vectors and metadata.

## Step 7: question answering

`rag.py`:
1. embeds the question;
2. asks Chroma for Top-K nearest chunks;
3. assembles context with source labels;
4. sends the question and context to the chat model;
5. returns the answer and retrieved source metadata.

This baseline does not implement a separate reranker. Add one after first-stage retrieval if evaluation shows that candidate ordering needs improvement.

## Step 8: API

`main.py` exposes:
- `GET /health`
- `POST /ingest`
- `POST /ask`

FastAPI automatically provides interactive API documentation at `/docs`.

## Run it

```bash
pip install -r requirements-app.txt
cp .env.example .env
# Edit .env and add OPENAI_API_KEY
uvicorn rag_app.main:app --reload
```

Then:
1. Open `/docs`.
2. Call `/ingest` with a supported document.
3. Call `/ask` with a question answered by that document.
4. Inspect returned sources and test questions whose answers are absent.

## GitHub publishing

```bash
git init
git add .
git commit -m "Build RAG learning project"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/rag-learning-hub.git
git push -u origin main
```

## Next implementation milestones

1. Add unit tests for loaders and chunking.
2. Add upload size limits, generated filenames and authentication.
3. Add OCR and table-aware extraction.
4. Add document versioning and deletion.
5. Add hybrid search.
6. Add reranking.
7. Add an evaluation dataset and Ragas/DeepEval experiments.
8. Add Langfuse tracing.
9. Move ingestion to a background queue.
10. Containerize and deploy; introduce Kubernetes when appropriate.

Do not describe the starter as production-ready until the relevant security, reliability and operational controls are implemented and tested.
