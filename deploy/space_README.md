---
title: Kérdezd a TVSZ-t!
emoji: 📘
colorFrom: blue
colorTo: indigo
sdk: gradio
sdk_version: 6.32.0
python_version: "3.12"
app_file: app.py
pinned: false
short_description: RAG a BME VIK szabályzataihoz, pontos bekezdés-hivatkozással
---

# Kérdezd a TVSZ-t!

RAG-alapú asszisztens a **BME VIK-re érvényes** tanulmányi szabályzatokhoz, amely minden válaszában a pontos bekezdést idézi
(pl. `[TVSZ 60. § (4)]`), és az idézeteket a forrásszövegben ellenőrzi.

Ez a Space pontosan azt a folyamatot futtatja, amelyet a projektben kiértékeltünk (test: válaszhelyesség 0,95, retrieval hit@5 0,96):
szótáras + LLM-es lekérdezés-átírás → BM25 ∥ bge-m3 → RRF → bge-reranker-v2-m3 → zajszűrés → kereszthivatkozás-bővítés →
válasz pontos hivatkozással.

Kód, kiértékelő halmaz, eredmények és fejlesztési napló: https://github.com/VarMattew/kerdezd-a-tvszt

> Nem hivatalos tájékoztatás (BME „AI in Practice” kurzusprojekt). Döntés előtt mindig ellenőrizd az eredeti szabályzatot.
