"""Hybrid retrieval: BM25 for exact terms, embeddings for meaning, merged with
reciprocal rank fusion (RRF)."""
import re

import numpy as np
from rank_bm25 import BM25Okapi

from .chunk import Chunk

TOK = re.compile(r"[a-z0-9£]+")


def tokens(s: str) -> list[str]:
    return TOK.findall(s.lower())


def rrf(rankings: list[list[int]], k: int = 60) -> list[int]:
    score: dict[int, float] = {}
    for r in rankings:
        for pos, i in enumerate(r):
            score[i] = score.get(i, 0) + 1 / (k + pos + 1)
    return sorted(score, key=score.get, reverse=True)


class Retriever:
    def __init__(self, chunks: list[Chunk], embed_model: str | None = "sentence-transformers/all-MiniLM-L6-v2"):
        self.chunks = chunks
        self.bm25 = BM25Okapi([tokens(c.heading + " " + c.text) for c in chunks])
        self.model, self.emb = None, None
        if embed_model:
            from sentence_transformers import SentenceTransformer

            self.model = SentenceTransformer(embed_model, device="cpu")
            self.emb = self.model.encode([c.heading + ". " + c.text for c in chunks], normalize_embeddings=True)

    def search(self, query: str, k: int = 5, mode: str = "hybrid") -> list[Chunk]:
        n = min(50, len(self.chunks))
        bm = list(np.argsort(-self.bm25.get_scores(tokens(query)))[:n])
        if mode == "bm25" or self.model is None:
            order = bm
        else:
            q = self.model.encode([query], normalize_embeddings=True)[0]
            dense = list(np.argsort(-(self.emb @ q))[:n])
            order = dense if mode == "dense" else rrf([bm, dense])
        return [self.chunks[i] for i in order[:k]]
