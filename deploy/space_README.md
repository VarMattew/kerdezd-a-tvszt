---
title: Kérdezd a TVSZ-t! – Ask the TVSZ!
emoji: 📘
colorFrom: blue
colorTo: indigo
sdk: gradio
sdk_version: 6.32.0
python_version: "3.12"
app_file: app.py
pinned: false
short_description: RAG over BME VIK regulations with exact paragraph citations
---

# Kérdezd a TVSZ-t! – Ask the TVSZ!

A RAG assistant for the academic regulations that apply to BME's Faculty of Electrical Engineering and Informatics (VIK).
Every answer cites the exact paragraph (e.g. `[TVSZ 60. § (4)]`), and the quotes are verified against the source text.
You can ask in English, Hungarian or student slang; the regulations themselves are in Hungarian.

This Space runs exactly the pipeline evaluated in the project (test split: answer correctness 0.95, retrieval hit@5 0.96):
glossary + LLM query rewriting → BM25 ∥ bge-m3 → RRF → bge-reranker-v2-m3 → noise filter → cross-reference expansion →
answer with exact citations.

Code, evaluation set, results and development log: https://github.com/VarMattew/kerdezd-a-tvszt

> Not official guidance (BME “AI in Practice” course project). Always check the original regulation before making a decision.
