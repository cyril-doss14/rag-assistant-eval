# Retrieval Evaluation for a RAG Assistant

A small labelled comparison of BM25, embedding and hybrid retrieval over public GOV.UK guidance.

## Key results

<!-- KEY:START -->
| Metric | Value |
|---|---:|
| Labelled questions | 12 |
| BM25 hit@5 | 100.0% |
| BM25 MRR | 0.896 |
| Hybrid MRR | 0.833 |
<!-- KEY:END -->

![Mean reciprocal rank by retrieval method](results/retrieval.png)

[![GitHub Actions](https://github.com/cyril-doss14/rag-assistant-eval/actions/workflows/ci.yml/badge.svg)](https://github.com/cyril-doss14/rag-assistant-eval/actions/workflows/ci.yml) ![Python 3.11](https://img.shields.io/badge/Python-3.11-3776AB) [![MIT licence](https://img.shields.io/badge/Licence-MIT-28704A)](LICENSE)

### Demo preview

![Gradio demo showing a retrieved GOV.UK passage and its source link](docs/demo.png)

The [Space folder](space/) is ready to upload to a Gradio Space. To preview locally, install `space/requirements.txt`, then run `cd space && python app.py`. The app builds the GOV.UK search index on startup and retries if indexing fails.

## Problem

Measure whether a retrieval system surfaces the source page needed to answer a question.

## Data

Public [GOV.UK guidance](https://www.gov.uk/) and a repository-owned labelled evaluation set.

## Approach

Fetch guidance, split it into chunks, compare retrieval strategies and report hit rate and mean reciprocal rank. The app can answer extractively without an API key.

## Results

<!-- RESULTS:START -->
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

## What I'd do next

Expand the question set and independently review answer faithfulness and relevance.

## How to run

Generated-answer scoring requires an Anthropic key. Human grading is a separate step.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
make setup
make run
make test
```

Metrics and charts go to `results/`. Runs update the results in this README.

## What I learned

- I separate finding the right source from generating the right answer.
- I keep BM25 as a baseline for terminology-heavy questions.
- I check source availability before treating a missed page as a retrieval failure.
