# 03. Document ingestion: getting content into RAG

Ingestion is the process of bringing source data into the knowledge base and preparing it for later retrieval. It is more than simply uploading a PDF.

## 1. Identify source types

| Source | Common extraction approach | Important consideration |
|---|---|---|
| Text-based PDF | PyMuPDF or pypdf | Reading order, columns, tables and page metadata |
| Scanned PDF | OCR or document AI | Pages may contain images instead of selectable text |
| DOCX | python-docx | Include headings, tables and lists where needed |
| TXT / Markdown | Standard file I/O | Preserve heading structure |
| HTML | BeautifulSoup or HTML loader | Remove navigation, scripts and boilerplate |
| CSV | pandas / CSV parser | Preserve column names and row relationships |
| Excel | pandas / openpyxl | Sheet names, headers and merged cells |
| Database | SQL connector | Incremental extraction and permissions |
| Web pages | Web loader / crawler | Respect access, freshness and source identity |
| Source code | Language-aware parser | Preserve files, functions, classes and code structure |

## 2. PDF extraction

A text-based PDF has a text layer. Libraries such as PyMuPDF and pypdf can extract it. However, PDF layout is complicated:
- text may be arranged in columns;
- tables may be extracted in the wrong reading order;
- headers and footers may repeat;
- page numbers may become mixed with body text.

A scanned PDF may contain only page images. A normal text extractor can return an empty string. In that case, use OCR or a document AI service.

Always inspect extracted output. Successful execution does not prove that the extracted text is correct.

## 3. DOCX, TXT and HTML

DOCX extraction should include more than plain paragraphs if the document uses tables, headers or structured sections. TXT and Markdown are simpler, but still need encoding handling and metadata. HTML extraction should remove irrelevant navigation and scripts without deleting meaningful article content.

## 4. Metadata

Metadata describes the source and context of a chunk. Example:

```python
metadata = {
    "document_id": "engineering-guide-v3",
    "source": "engineering-guide.pdf",
    "page": 12,
    "section": "Environment setup",
    "version": "3",
    "department": "Engineering",
}
```

Why metadata matters:
- citations can identify a source and page;
- users can filter by document type or date;
- ingestion can track versions;
- duplicate content can be identified;
- permissions can be applied.

Important: metadata filters are not automatically security controls. The server must derive access scope from authenticated identity and enforce it on every retrieval.

## 5. Stable IDs and duplicate prevention

Do not create a random ID every time the same chunk is ingested. A stable ID can be derived from document ID, version, chunk position and/or content hash. Then use an upsert operation or replace strategy. This helps make ingestion idempotent.

## 6. Ingestion result tracking

For each file, record:
- document ID and version;
- source location;
- processing state;
- extracted page/record count;
- chunk count;
- embedding status;
- timestamps;
- error details and retry count.

Possible states: `queued`, `processing`, `completed`, `failed`, `retrying`.

## Example ingestion pseudocode

```python
def ingest_document(file):
    validate_file(file)
    document_id = get_stable_document_id(file)

    raw_records = extract_content(file)
    cleaned_records = preprocess(raw_records)
    chunks = chunk_records(cleaned_records)

    vectors = embedding_model.embed_documents(
        [chunk.text for chunk in chunks]
    )

    vector_store.upsert(
        ids=[chunk.id for chunk in chunks],
        texts=[chunk.text for chunk in chunks],
        embeddings=vectors,
        metadatas=[chunk.metadata for chunk in chunks],
    )

    mark_document_completed(document_id)
```

The method names are illustrative; each framework exposes its own API.

## When should you use OCR?

Use OCR when the PDF is scanned, the text extraction result is empty or badly incomplete, or important content exists only in images. OCR quality must also be evaluated, especially for tables, formulas and technical identifiers.

## Interview answer

"Ingestion starts by validating the source and selecting an appropriate loader. I extract text and structure, preserve page and document metadata, clean the content, chunk it, generate embeddings and upsert the vectors into the vector store. I track status and use stable IDs so that retries or re-ingestion do not create duplicate records."
