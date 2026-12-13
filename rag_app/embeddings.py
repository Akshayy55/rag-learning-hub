from openai import OpenAI
from . import config

def get_client():
    if not config.OPENAI_API_KEY:
        raise RuntimeError("Set OPENAI_API_KEY in .env")
    return OpenAI(api_key=config.OPENAI_API_KEY)

def embed_texts(texts: list[str]) -> list[list[float]]:
    if not texts:
        return []
    response = get_client().embeddings.create(
        model=config.EMBEDDING_MODEL,
        input=texts
    )
    return [item.embedding for item in response.data]
