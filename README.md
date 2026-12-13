# RAG Learning Hub — Complete Edition

A detailed, chapter-based learning book and hands-on starter project for Retrieval-Augmented Generation (RAG). This edition is deliberately explanatory: it teaches what each stage does, why it exists, when to use it, how it connects to the next stage, and what interviewers may ask.

## 1. Run the reading website

```bash
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -r requirements-docs.txt
mkdocs serve
```

Open the local URL printed in the terminal (usually http://127.0.0.1:8000).

## 2. Run the hands-on API

Use Python 3.10+.

```bash
pip install -r requirements-app.txt
cp .env.example .env
# Put your OpenAI API key in .env
uvicorn rag_app.main:app --reload
```

Open http://127.0.0.1:8000/docs. Upload a PDF, DOCX, TXT or MD document to `/ingest`, then ask a question using `/ask`.

## 3. Publish to GitHub

Create an empty GitHub repository, then from this directory:

```bash
git init
git add .
git commit -m "Add complete RAG Learning Hub"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/rag-learning-hub.git
git push -u origin main
```

Do not commit `.env`, API keys, uploaded private documents or a production vector database.

## What is included?

- Detailed lessons from document ingestion to production RAG.
- Full explanations of preprocessing, chunking, embeddings, vector databases, indexing, query-time retrieval, Top-K and reranking.
- Dedicated clarification chapter covering MySQL indexing vs vector indexing, document indexing vs query embedding, and Top-K vs HNSW search breadth.
- Mermaid architecture and sequence diagrams.
- Practical Python examples and a small FastAPI + ChromaDB + OpenAI learning implementation.
- Interview questions, scenario-based answers, glossary and revision checklist.

## Important distinction about the sample application

The application is a learning baseline, not production-secure. It demonstrates the core path. It does not implement authentication, tenant-level authorization, OCR, robust upload limits, background queues, hybrid search, reranking, Langfuse tracing, or Kubernetes deployment. Those topics are explained in the book as production extensions.
