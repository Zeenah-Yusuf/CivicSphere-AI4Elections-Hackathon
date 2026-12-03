from functools import lru_cache

import numpy as np
from sentence_transformers import SentenceTransformer

from app.core.config import settings


@lru_cache(maxsize=1)
def get_model() -> SentenceTransformer:
    return SentenceTransformer(settings.MODEL_NAME)


def encode(texts: list[str]) -> np.ndarray:
    return get_model().encode(texts, normalize_embeddings=True, batch_size=16, convert_to_numpy=True)


def encode_query(text: str) -> np.ndarray:
    return encode([text])[0]
