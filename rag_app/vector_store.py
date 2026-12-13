import chromadb
from . import config

_client = chromadb.PersistentClient(path=config.CHROMA_PATH)
_collection = _client.get_or_create_collection(
    name=config.COLLECTION_NAME,
    metadata={"hnsw:space": "cosine"}
)

def get_collection():
    return _collection
