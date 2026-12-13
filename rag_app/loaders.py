from pathlib import Path
from pypdf import PdfReader
from docx import Document

def extract_text(path: str) -> list[dict]:
    p = Path(path)
    ext = p.suffix.lower()

    if ext == ".pdf":
        reader = PdfReader(str(p))
        records = []
        for page_number, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            if text.strip():
                records.append({
                    "text": text,
                    "metadata": {"source": p.name, "page": page_number}
                })
        return records

    if ext == ".docx":
        doc = Document(str(p))
        text = "\\n".join(
            paragraph.text for paragraph in doc.paragraphs
            if paragraph.text.strip()
        )
        return [{"text": text, "metadata": {"source": p.name}}] if text else []

    if ext in {".txt", ".md"}:
        text = p.read_text(encoding="utf-8", errors="replace")
        return [{"text": text, "metadata": {"source": p.name}}] if text.strip() else []

    raise ValueError("Supported formats: PDF, DOCX, TXT and MD")
