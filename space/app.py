from functools import lru_cache
from html import escape

import gradio as gr

from scripts.fetch_corpus import PAGES, fetch
from src.chunk import split_doc
from src.generate import answer
from src.retrieve import Retriever


@lru_cache(maxsize=1)
def build_index():
    chunks = []
    for slug in PAGES:
        try:
            document = fetch(slug)
        except (OSError, ValueError):
            continue
        if document:
            chunks.extend(split_doc(slug, document["text"]))
    if not chunks:
        raise RuntimeError("GOV.UK guidance could not be fetched.")
    return Retriever(chunks)


def ask(question):
    question = question.strip()
    if not question or len(question) > 1000:
        return "Enter a question of up to 1,000 characters.", ""
    try:
        chunks = build_index().search(question)
    except (OSError, RuntimeError, ValueError):
        return "The search index is unavailable. Please try again shortly.", ""
    sources = "\n".join(
        f'<details><summary><a href="https://www.gov.uk/{chunk.doc}">'
        f'{escape(chunk.id)} · {escape(chunk.heading)}</a></summary><p>{escape(chunk.text)}</p></details>'
        for chunk in chunks)
    try:
        response = answer(question, chunks)
    except Exception:
        # Provider failures must preserve retrieved citations and never expose credentials.
        response = f"Claude is unavailable. Extract from the top result:\n\n{chunks[0].text[:500]} [{chunks[0].id}]"
    return response, sources


with gr.Blocks(title="Find UK work and visa guidance") as demo:
    gr.Markdown("# Find UK work and visa guidance\nAsk a question and inspect the matching GOV.UK passages.")
    question = gr.Textbox(label="Question", placeholder="What can I do on a Graduate visa?")
    submit = gr.Button("Search guidance", variant="primary")
    response = gr.Markdown()
    sources = gr.HTML()
    submit.click(ask, question, [response, sources])
    question.submit(ask, question, [response, sources])

if __name__ == "__main__":
    try:
        build_index()
    except (OSError, RuntimeError, ValueError):
        print("Initial GOV.UK indexing failed. The next query will retry.")
    demo.queue(default_concurrency_limit=1).launch()
