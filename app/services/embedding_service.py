import hashlib
from typing import Any, List


class EmbeddingService:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2") -> None:
        self.model_name = model_name
        self.model = None
        try:
            from sentence_transformers import SentenceTransformer

            self.model = SentenceTransformer(model_name)
        except Exception:
            self.model = None

    def embed_text(self, text: str) -> List[float]:
        if self.model is not None:
            return self.model.encode(text).tolist()
        return self._fallback_embedding(text)

    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        if self.model is not None:
            return self.model.encode(texts, batch_size=16).tolist()
        return [self._fallback_embedding(text) for text in texts]

    def _fallback_embedding(self, text: str) -> List[float]:
        digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
        values = []
        for index in range(8):
            values.append(float(int(digest[index * 2:index * 2 + 2], 16) % 100) / 100.0)
        return values
