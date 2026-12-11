# RAG assistant you can evaluate

A retrieval-augmented assistant over UK visa and right-to-work guidance from GOV.UK, built so that its quality is **measured**, not assumed: retrieval hit rate and MRR per retrieval method, an LLM judge for faithfulness, and a small hand-labelled set. It ships as a FastAPI service with a Dockerfile and CI, ready for Cloud Run.

## How it works

1. **Corpus**: `scripts/fetch_corpus.py` pulls ten guidance pages from the public [GOV.UK Content API](https://content-api.publishing.service.gov.uk/) and turns them into Markdown.
2. **Chunking**: sections are split on headings into ~900-character chunks with overlap, each keeping its heading.
3. **Retrieval**: BM25 for exact terms (salary figures, visa names) plus `all-MiniLM-L6-v2` embeddings for meaning, merged with reciprocal rank fusion.
4. **Answering**: Claude answers from the retrieved chunks only and cites them like `[graduate-visa#4]`. Without an API key it falls back to an extractive answer, so everything still runs.
5. **Evaluation** (`make eval`):
   - `eval/questions.jsonl`: 12 questions, each labelled with the page that answers it → hit@5 and MRR for BM25, dense and hybrid retrieval.
   - LLM judge: faithfulness and relevance scores, 1–5.
   - `eval/human_labels.csv`: created on the first run; mark each answer `yes`/`no` and run again for a hand-checked accuracy.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
make setup
make data                          # fetch GOV.UK pages
export ANTHROPIC_API_KEY=...       # optional, for generated answers and the judge
make eval                          # writes results/ and updates this README
make serve                         # http://127.0.0.1:8000/docs
make test
```

Ask it something:

```bash
curl -X POST localhost:8000/ask -H 'content-type: application/json' \
  -d '{"question":"How long is a Graduate visa after a master'"'"'s?"}'
```

## Deploy to Cloud Run

```bash
gcloud run deploy rag-assistant --source . --region europe-west2 \
  --set-env-vars ANTHROPIC_API_KEY=... --memory 2Gi --allow-unauthenticated
```

CI (`.github/workflows/ci.yml`) runs the tests on every push.

## Results

<!-- RESULTS:START -->
### Results

Corpus: 578 chunks from GOV.UK guidance. 12 evaluation questions, each labelled with the page that answers it.

**Retrieval** (does the right page appear in the top 5?)

| mode   |   hit@5 |   mrr |
|:-------|--------:|------:|
| bm25   |    1.00 |  0.90 |
| dense  |    0.92 |  0.72 |
| hybrid |    1.00 |  0.83 |

**Answers**: LLM judge faithfulness not run (no API key), relevance not run (1-5).
Hand-checked correct: fill in eval/human_labels.csv and rerun.

Verified on 11 December 2026 against ten public GOV.UK pages. Four tests passed. BM25 and hybrid retrieved the expected page for all 12 questions. BM25 ranked it earlier on average. This is a small retrieval benchmark. Generated-answer scoring and human review remain pending.
<!-- RESULTS:END -->

## Notes

The guidance changes often, so answers are only as current as the last `make data`. This is a portfolio project, not immigration advice.
