"""Answer from retrieved chunks only, with citations. Uses the Anthropic API when
ANTHROPIC_API_KEY is set, otherwise returns an extractive answer."""
import os

from .chunk import Chunk

MODEL = os.environ.get("RAG_MODEL", "claude-haiku-5-5")
PROMPT = """Answer the question using only the sources below. Cite sources in square
brackets like [skilled-worker-visa#3]. If the sources don't contain the answer,
say you don't know.

{ctx}

Question: {q}"""


def context(chunks: list[Chunk]) -> str:
    return "\n\n".join(f"[{c.id}] ({c.heading})\n{c.text}" for c in chunks)


def answer(q: str, chunks: list[Chunk]) -> str:
    if not os.environ.get("ANTHROPIC_API_KEY"):
        top = chunks[0] if chunks else None
        return f"{top.text[:500]} [{top.id}]" if top else "I don't know."
    import anthropic

    msg = anthropic.Anthropic().messages.create(
        model=MODEL, max_tokens=600, messages=[{"role": "user", "content": PROMPT.format(ctx=context(chunks), q=q)}]
    )
    return msg.content[0].text
