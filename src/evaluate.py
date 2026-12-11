"""Measure retrieval (hit rate, MRR) per mode, and answer quality with an LLM judge
plus a small hand-labelled set."""
import json
import os
from pathlib import Path

import pandas as pd

from .chunk import load_corpus
from .generate import MODEL, answer, context
from .readme import put_results
from .retrieve import Retriever

QS = Path("eval/questions.jsonl")
LABELS = Path("eval/human_labels.csv")
OUT = Path("results")

JUDGE = """You are grading an answer produced from retrieved sources.
Sources:
{ctx}

Question: {q}
Answer: {a}

Score 1-5 for FAITHFUL (every claim supported by the sources) and 1-5 for
RELEVANT (answers the question). Reply as JSON: {{"faithful": n, "relevant": n}}"""


def retrieval_scores(ret: Retriever, qs: list[dict], k: int = 5) -> pd.DataFrame:
    rows = []
    for mode in ["bm25", "dense", "hybrid"]:
        hits, rr = 0, 0.0
        for q in qs:
            docs = [c.doc for c in ret.search(q["question"], k, mode)]
            if q["doc"] in docs:
                hits += 1
                rr += 1 / (docs.index(q["doc"]) + 1)
        rows.append({"mode": mode, f"hit@{k}": hits / len(qs), "mrr": rr / len(qs)})
    return pd.DataFrame(rows)


def judge(q, a, chunks) -> dict | None:
    if not os.environ.get("ANTHROPIC_API_KEY"):
        return None
    import anthropic

    t = anthropic.Anthropic().messages.create(model=MODEL, max_tokens=100, messages=[
        {"role": "user", "content": JUDGE.format(ctx=context(chunks), q=q, a=a)}]).content[0].text
    try:
        return json.loads(t[t.index("{"): t.rindex("}") + 1])
    except ValueError:
        return None


def main():
    OUT.mkdir(exist_ok=True)
    chunks = load_corpus()
    qs = [json.loads(l) for l in QS.read_text().splitlines() if l.strip()]
    ret = Retriever(chunks)
    rs = retrieval_scores(ret, qs)
    answers = []
    for q in qs:
        top = ret.search(q["question"], 5)
        a = answer(q["question"], top)
        answers.append({"question": q["question"], "answer": a, **(judge(q["question"], a, top) or {})})
    adf = pd.DataFrame(answers)
    adf.to_csv(OUT / "answers.csv", index=False)
    if not LABELS.exists():
        adf[["question", "answer"]].assign(correct_yes_no="").to_csv(LABELS, index=False)
    lab = pd.read_csv(LABELS)
    human = lab["correct_yes_no"].dropna().astype(str).str.lower().isin(["yes", "y", "1"]).mean() if lab["correct_yes_no"].notna().any() else None
    m = {"chunks": len(chunks), "questions": len(qs), "retrieval": rs.to_dict("records"),
         "judge_faithful": float(adf["faithful"].mean()) if "faithful" in adf else None,
         "judge_relevant": float(adf["relevant"].mean()) if "relevant" in adf else None,
         "human_correct_rate": human}
    (OUT / "metrics.json").write_text(json.dumps(m, indent=2))
    rep = f"""### Results

Corpus: {len(chunks)} chunks from GOV.UK guidance. {len(qs)} evaluation questions, each labelled with the page that answers it.

**Retrieval** (does the right page appear in the top 5?)

{rs.to_markdown(index=False, floatfmt='.2f')}

**Answers**: LLM judge faithfulness {m['judge_faithful'] if m['judge_faithful'] is not None else 'not run (no API key)'}, relevance {m['judge_relevant'] if m['judge_relevant'] is not None else 'not run'} (1-5).
Hand-checked correct: {f"{human:.0%}" if human is not None else "fill in eval/human_labels.csv and rerun"}.
"""
    (OUT / "REPORT.md").write_text(rep)
    put_results(rep)
    print(rep)


if __name__ == "__main__":
    main()
