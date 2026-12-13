import hashlib
from pathlib import Path
from . import config
from .loaders import extract_text
from .chunking import split_text
from .embeddings import embed_texts
from .vector_store import get_collection

def ingest_file(path: str) -> dict:
    records = extract_text(path)
    chunks, metadatas, ids = [], [], []

    for record_index, record in enumerate(records):
        pieces = split_text(
            record["text"], config.CHUNK_SIZE, config.CHUNK_OVERLAP
        )
        for chunk_index, piece in enumerate(pieces):
            metadata = dict(record["metadata"])
            metadata.update({
                "record_index": record_index,
                "chunk_index": chunk_index
            })
            stable_value = (
                f"{Path(path).name}:{record_index}:{chunk_index}:{piece}"
            )
            chunk_id = hashlib.sha256(
                stable_value.encode("utf-8")
            ).hexdigest()

            ids.append(chunk_id)
            chunks.append(piece)
            metadatas.append(metadata)

    if not chunks:
        return {"file": Path(path).name, "chunks_added": 0}

    vectors = embed_texts(chunks)
    get_collection().upsert(
        ids=ids,
        documents=chunks,
        metadatas=metadatas,
        embeddings=vectors
    )
    return {"file": Path(path).name, "chunks_added": len(chunks)}
