"""Split documents into overlapping chunks that keep their heading for context."""
import re
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Chunk:
    id: str
    doc: str
    heading: str
    text: str


def split_doc(doc: str, text: str, max_chars: int = 900, overlap: int = 150) -> list[Chunk]:
    chunks, heading, buf = [], "", ""
    sections = re.split(r"\n(?=#{1,3} )", text)
    for sec in sections:
        lines = sec.strip().splitlines()
        if not lines:
            continue
        if lines[0].startswith("#"):
            heading = lines[0].lstrip("# ").strip()
            body = "\n".join(lines[1:]).strip()
        else:
            body = sec.strip()
        start = 0
        while start < len(body):
            piece = body[start:start + max_chars]
            if piece.strip():
                chunks.append(Chunk(f"{doc}#{len(chunks)}", doc, heading, piece.strip()))
            start += max_chars - overlap
    return chunks


def load_corpus(folder: Path = Path("data/raw/docs")) -> list[Chunk]:
    out = []
    for p in sorted(folder.glob("*.md")):
        out += split_doc(p.stem, p.read_text(encoding="utf-8"))
    return out
