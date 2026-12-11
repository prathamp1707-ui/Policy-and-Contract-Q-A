
import numpy as np


class VectorStore:
    """In-memory vector search using cosine similarity."""

    def __init__(self):
        self.vectors = None
        self.chunks = []

    def build(self, vectors, chunks: list[dict]) -> None:
        vectors = np.asarray(vectors, dtype="float32")

        if vectors.ndim != 2 or len(vectors) != len(chunks) or len(chunks) == 0:
            raise ValueError("Embedding vectors and chunks do not match.")

        norms = np.linalg.norm(vectors, axis=1, keepdims=True)
        self.vectors = vectors / np.maximum(norms, 1e-12)
        self.chunks = chunks

    def search(self, query_vector, top_k: int = 5, min_score: float = 0.30):
        if self.vectors is None:
            return []

        query_vector = np.asarray(query_vector, dtype="float32")

        if query_vector.ndim == 1:
            query_vector = query_vector.reshape(1, -1)

        if query_vector.shape[1] != self.vectors.shape[1]:
            raise ValueError("Query and document embedding dimensions do not match.")

        norm = np.linalg.norm(query_vector, axis=1, keepdims=True)
        query_vector = query_vector / np.maximum(norm, 1e-12)

        scores = np.dot(self.vectors, query_vector[0])
        indices = np.argsort(scores)[::-1][:min(max(1, top_k), len(self.chunks))]

        results = []

        for idx in indices:
            score = float(scores[idx])

            if score < min_score:
                continue

            item = dict(self.chunks[int(idx)])
            item["score"] = score
            results.append(item)

        return results
