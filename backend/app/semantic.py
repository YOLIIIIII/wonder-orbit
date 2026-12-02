"""Offline E5 ONNX embeddings and small content-addressed, per-database index.

No network requests, persisted personal vectors, database writes, or model downloads.
The current transaction's Stars are authoritative, including edits/deletions/rollback.
"""

from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from threading import RLock
from typing import Protocol
from weakref import WeakKeyDictionary
import math

ROOT = Path(__file__).resolve().parents[2]
MODEL_ID = "intfloat/multilingual-e5-small@614241f622f53c4eeff9890bdc4f31cfecc418b3/int8"
FILES = {
    "model.onnx": "dd476dd0c2514e9b9be83aeb3853fac0763e0bdf4a71645407587d77c48a2d88",
    "tokenizer.json": "0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39",
}


class EmbeddingProvider(Protocol):
    def embed(self, texts: list[str]) -> list[list[float]]: ...


class SemanticRetriever(Protocol):
    def search(self, query: str, limit: int = 10) -> list[dict]: ...


class EmbeddingUnavailable(ValueError):
    pass


class LocalE5:
    def __init__(self, directory):
        import numpy as np
        import onnxruntime as ort
        from tokenizers import Tokenizer

        directory = Path(directory)
        for name, expected in FILES.items():
            if sha256((directory / name).read_bytes()).hexdigest() != expected:
                raise EmbeddingUnavailable("embedding_integrity_error")
        self.np = np
        self.tokenizer = Tokenizer.from_file(str(directory / "tokenizer.json"))
        self.tokenizer.enable_truncation(max_length=512)
        self.tokenizer.enable_padding(pad_id=1, pad_token="<pad>")
        options = ort.SessionOptions()
        options.intra_op_num_threads = 2
        self.model = ort.InferenceSession(
            str(directory / "model.onnx"), sess_options=options, providers=["CPUExecutionProvider"]
        )
        self.lock = RLock()

    def embed(self, texts):
        if not texts or len(texts) > 32 or any(not t.strip() or len(t) > 14000 for t in texts):
            raise EmbeddingUnavailable("invalid_embedding_input")
        with self.lock:
            encoded = self.tokenizer.encode_batch(texts)
            inputs = {
                "input_ids": self.np.array([e.ids for e in encoded], dtype="int64"),
                "attention_mask": self.np.array([e.attention_mask for e in encoded], dtype="int64"),
            }
            names = {i.name for i in self.model.get_inputs()}
            if "token_type_ids" in names:
                inputs["token_type_ids"] = self.np.zeros_like(inputs["input_ids"])
            output = self.model.run(None, inputs)[0]
            mask = inputs["attention_mask"][..., None]
            pooled = (output * mask).sum(axis=1) / mask.sum(axis=1)
            return [normalize(row.tolist()) for row in pooled]


def normalize(vector):
    if len(vector) != 384 or any(not math.isfinite(v) for v in vector):
        raise EmbeddingUnavailable("invalid_embedding_vector")
    norm = math.sqrt(sum(v * v for v in vector))
    if norm <= 0:
        raise EmbeddingUnavailable("invalid_embedding_vector")
    return [v / norm for v in vector]


@lru_cache(maxsize=2)
def load_provider(directory):
    return LocalE5(directory)


def get_provider():
    from .config import settings

    config = settings()
    if not config.semantic_enabled:
        raise EmbeddingUnavailable("embedding_disabled")
    directory = Path(config.embedding_model_dir)
    if not directory.is_absolute():
        directory = ROOT / directory
    try:
        return load_provider(str(directory))
    except Exception:
        # Never expose filesystem, provider errors or personal text to the model.
        raise EmbeddingUnavailable("embedding_unavailable") from None


_indexes = WeakKeyDictionary()
_lock = RLock()


def chunks(star):
    # Keep all raw text, description and tags. Chunk long fields instead of
    # silently truncating a Star at the encoder's 512-token window.
    header = f"{star.title}\n{star.category}\n{' '.join(star.tags)}"
    result = []
    for field in (star.description, star.original_text):
        result.extend(header + "\n" + field[i : i + 450] for i in range(0, len(field), 400))
    return ["passage: " + text for text in dict.fromkeys(result or [header])]


def similarities(session, stars, query):
    provider = get_provider()
    engine = session.get_bind()
    with _lock:
        previous = _indexes.get(engine, {})
        current = {}
        for star in stars:
            texts = chunks(star)
            key = sha256((MODEL_ID + "\n" + "\n".join(texts)).encode()).hexdigest()
            if key in previous:
                vectors = previous[key]
            else:
                vectors = []
                for i in range(0, len(texts), 16):
                    batch = provider.embed(texts[i : i + 16])
                    if len(batch) != len(texts[i : i + 16]):
                        raise EmbeddingUnavailable("invalid_embedding_batch")
                    vectors.extend(normalize(v) for v in batch)
            current[key] = vectors
        query_vector = normalize(provider.embed(["query: " + query])[0])
        scores = {}
        for star in stars:
            key = sha256((MODEL_ID + "\n" + "\n".join(chunks(star))).encode()).hexdigest()
            scores[star.id] = max(sum(a * b for a, b in zip(query_vector, v)) for v in current[key])
        # Publish only a fully successful refresh; stale/deleted content is pruned.
        _indexes[engine] = current
        return scores
