"""Tiny API: POST /ask {"question": "..."} returns an answer with its sources."""
from functools import lru_cache

from fastapi import FastAPI
from pydantic import BaseModel

from src.chunk import load_corpus
from src.generate import answer
from src.retrieve import Retriever

app = FastAPI(title="UK visa guidance RAG")


class Ask(BaseModel):
    question: str
    k: int = 5


@lru_cache
def retriever() -> Retriever:
    return Retriever(load_corpus())


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/ask")
def ask(q: Ask):
    top = retriever().search(q.question, q.k)
    return {"answer": answer(q.question, top), "sources": [{"id": c.id, "heading": c.heading} for c in top]}
