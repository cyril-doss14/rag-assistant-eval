---
title: UK Work and Visa Guidance
sdk: gradio
sdk_version: 5.49.1
python_version: "3.11"
app_file: app.py
license: mit
preload_from_hub:
  - sentence-transformers/all-MiniLM-L6-v2
---

The app starts by fetching public GOV.UK guidance and builds a cached BM25 and MiniLM search index. Open the cited passages beneath each answer. For the authoritative guidance, follow the GOV.UK links.

Set the optional Space secret `ANTHROPIC_API_KEY` to enable Claude synthesis. Set the variable `RAG_MODEL` to select a Claude model available to your account. The default is extractive when no key is configured.

The files under this folder are a self-contained copy of the repository's retrieval, corpus and generation modules.
