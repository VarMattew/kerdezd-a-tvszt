# Kérdezd a TVSZ-t! (`kerdezd-a-tvszt`)

RAG-alapú chatbot a **BME VIK-re érvényes** tanulmányi szabályzatokhoz (TVSZ, kari szabályzatok, tárgyadatlapok), amely minden válaszában **a pontos bekezdést idézi** (pl. `[TVSZ 56. § (1)]`).

> BME „AI in Practice” félévközi feladat (17. téma). Nem hivatalos tájékoztatás: mindig ellenőrizd az eredeti szabályzatot.

**Állapot:** fejlesztés alatt (F6 kész: kísérletek, RAG-triád, bíró-validálás; test: retrieval hit@5 0,96, válaszhelyesség 0,95, kereszthivatkozás-bővítéssel 0,97; a bíró és a kézi pontozás egyezése: kappa 0,80). A részletes terv: [TERV.md](TERV.md), a fejlesztési napló: [docs/NAPLO.md](docs/NAPLO.md).

- 🌐 Demó (Hugging Face Spaces, ZeroGPU): https://huggingface.co/spaces/MattewVar/kerdezd-a-tvszt
- 📊 Kiértékelés: 86 kérdés ([eval/questions.jsonl](eval/questions.jsonl)), eredmények: [results/](results/); a baseline-számok a [TERV 3.1](TERV.md#31-kiértékelő-halmaz-cél-80100-kérdés-minimum-50) alatt

## Fejlesztői környezet

```bash
uv sync
cp .env.example .env   # majd töltsd ki az API-kulcsokat
uv run pytest
```

Adatok letöltése és a beszkennelt dokumentumok OCR-ezése:

```bash
uv run python scripts/fetch.py
uv run python scripts/ocr_pdf.py
uv run python scripts/build_chunks.py   # -> data/processed/chunks.jsonl
uv run python scripts/build_index.py    # -> data/index/ (BM25 + bge-m3; CPU-n ~40 perc)
```

Kérdezés parancssorból (a `.env`-ben kell a `GROQ_API_KEY` és a `GEMINI_API_KEY`):

```bash
uv run python scripts/ask.py "Mennyibe kerül a harmadik vizsga ugyanabból a tárgyból?"
uv run python scripts/ask.py "Bebuktam a zh-t, mi lesz az aláírással?" --baseline   # F3-as baseline-nal
```

Az alapértelmezett folyamat (`configs/final.yaml`): szótáras + LLM-es lekérdezés-átírás → BM25 ∥ bge-m3 → RRF → `bge-reranker-v2-m3` → zajszűrés → kereszthivatkozott bekezdések hozzáfűzése → válasz pontos hivatkozással. Minden lépés kapcsolható (`RAGConfig`); a reranker CPU-n kérdésenként kb. 10 s.

Webes felület helyben és a Space frissítése (a `.env`-ben `HF_TOKEN` kell; a Space-en a `GROQ_API_KEY` és a `GEMINI_API_KEY` titokként van megadva):

```bash
uv run python app.py                    # http://127.0.0.1:7860
uv run python scripts/deploy_space.py   # kód + index + gyorsítótár -> <HF-felhasználó>/kerdezd-a-tvszt (ZeroGPU)
```

Kiértékelés (`results/<név>.json` + `results/summary.csv`):

```bash
uv run python eval/run.py --name retrieval --split all --modes bm25 dense hybrid   # csak keresés, LLM nélkül
uv run python eval/run.py --name answers --split test --answers                   # generálás + LLM-bíró (kvótát fogyaszt)
uv run python eval/run.py --name baseline --split test --answers --cfg rewrite=none rerank="" min_score=0 crossref=0
uv run python eval/ablate.py configs/f5_shortlist.yaml --split test                # retrieval-ablációk
```

F6-kísérletek:

```bash
uv run python scripts/build_variants.py noheader fixed512 recursive   # E2/E3 korpuszváltozatok (CPU-n változatonként ~1 óra)
uv run python eval/ablate.py configs/f6_retrieval.yaml --split all     # E2 chunkolás, E3 fejléc, E10 RRF k
uv run python eval/context_ablation.py --split all                     # E8/E9/E12: mi kerül az LLM elé (LLM nélkül)
uv run python eval/regen.py --name f6_e11_gptoss120b --from results/f5_final_answers_test_qwen.json \
    --models groq:openai/gpt-oss-120b                                   # E11/E9: generálás rögzített kontextusból
uv run python eval/triad.py results/f5_final_answers_test_qwen.json    # RAG-triád (referencia nélkül)
uv run python eval/judge_validation.py make results/baseline_answers_test.json results/f5_final_answers_test_qwen.json
uv run python eval/judge_validation.py score                           # kézi pontozás vs. bíró (kappa)
```

A kiértékelő halmaz újraépítése: `eval/build_questions.py` (jelöltek) → kézi átnézés (`eval/review.jsonl`, `eval/handwritten.jsonl`, `eval/gold_additions.jsonl`) → `eval/finalize_questions.py`.

Az OCR-hez Tesseract magyar nyelvi modell kell (Windows + MSYS2: `pacman -S mingw-w64-ucrt-x86_64-tesseract-ocr mingw-w64-ucrt-x86_64-tesseract-data-hun`). A tessdata útvonala a `TESSDATA_PREFIX` környezeti változóval állítható.

## Tapasztalatok és tanulságok

Lásd: [docs/NAPLO.md](docs/NAPLO.md). A végleges összefoglaló a projekt végén kerül ide.
