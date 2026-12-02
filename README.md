# Kérdezd a TVSZ-t! – Ask the TVSZ! (`kerdezd-a-tvszt`)

A RAG chatbot for the academic regulations that apply to **BME's Faculty of Electrical Engineering and Informatics (VIK)**:
the Code of Studies and Examinations (TVSZ), the fees and benefits regulation (TJSZ), faculty rules, final exam rules, curricula
and student guides. Every answer **cites the exact paragraph** (e.g. `[TVSZ 60. § (4)]`) and every quote is verified against the
source text.

> BME “AI in Practice” mid-term project, topic 17. Not official guidance: always check the original regulation.

- 🌐 **Live demo** (Hugging Face Spaces, ZeroGPU): https://huggingface.co/spaces/MattewVar/kerdezd-a-tvszt
- 📊 **Evaluation set:** 86 hand-checked questions ([eval/questions.jsonl](eval/questions.jsonl)), results in [results/](results/)
- 📓 **Development log** (Hungarian, one entry per phase, with the verbatim prompts): [docs/NAPLO.md](docs/NAPLO.md); original plan: [TERV.md](TERV.md)

The regulations and the evaluation questions are in Hungarian (that is the domain). You can ask in English, Hungarian or student
slang; the answer follows the language of the question.

## Results at a glance

Test split (59 questions; the configuration was chosen on the 27-question dev split before running the test).
Answer correctness is scored by an LLM judge (`gemini-3.5-flash-lite`) that we validated against manual grading (see below).

| | Baseline (BM25 + bge-m3 + RRF) | **Final system** |
|---|---|---|
| retrieval hit@5 / MRR | 0.81 / 0.73 | **0.96 / 0.87** |
| gold paragraph reaches the LLM (context hit) | 0.81 | **0.96** |
| **answer correctness** | 0.80 | **0.95** (0.97 with cross-reference expansion, see E8) |
| false “I don't know” on answerable questions | 15% | **2%** |
| correct refusal on unanswerable questions | 100% | **100%** |
| citation precision / recall | 0.82 / 0.83 | **0.88 / 0.91** |
| quotes found verbatim in the source | 0.86 | 0.85 |
| groundedness (RAG triad, reference-free) | 0.99 | **1.00** |

**Judge validation:** 25 blind, manually graded answers vs. the LLM judge: **88% agreement, Cohen's kappa 0.80** (linear 0.87).
In all three disagreements the judge was the *stricter* one, so the reported correctness is, if anything, an underestimate.

## How it works

```
question ─► query variants: original · slang glossary expansion · LLM rewrite to official Hungarian terms (gpt-oss-20b)
         ─► BM25 (Snowball Hungarian) ∥ bge-m3 dense (FAISS) for every variant ─► Reciprocal Rank Fusion (k=60)
         ─► bge-reranker-v2-m3 cross-encoder on the top 15 ─► noise filter (probability ≥ 0.05, at most 5 chunks)
         ─► + up to 2 paragraphs cross-referenced by the selected ones (“see § 60 (4)”)
         ─► answer by qwen3.8-27b (Groq) as JSON with [S1] markers and verbatim quotes
         ─► quotes checked against the source (rapidfuzz) ─► [S1] replaced by the exact citation, e.g. [TVSZ 60. § (4)]
```

- **Corpus:** 43 public documents (TVSZ, TJSZ, faculty regulations, final exam and specialisation rules, internship rules,
  BSc/MSc/BProf programme curricula, academic calendar, guides), listed in [data/sources.yaml](data/sources.yaml). The scanned TJSZ was OCR-ed (Tesseract, Hungarian model).
- **Course pages:** the public course data sheets on portal.vik.bme.hu refuse automated access (HTTP 403), and we did not try to get
  around that. Course information (credits, recommended semester, assessment type, prerequisites where given) therefore comes from the
  official programme curricula of the faculty: 472 course records, each cited like `[Villamosmérnöki MSc képzési program – mintatanterv: Önálló laboratórium]`.
- **Structure-aware chunking:** a span-level PDF parser recognises chapters, §, paragraphs, items, annexes and footnotes, so every chunk
  is one paragraph with a stable id (`tvsz:54:4`) and a human citation (`TVSZ 54. § (4)`). 5,191 chunks; a stratified 30-chunk audit was 30/30 correct.
- **Context header:** each chunk is indexed as `document › chapter › § › paragraph` + text, so an otherwise vague paragraph
  (“The prerequisites defined in paragraph (3)…”) can still be found.
- **Generation prompt:** [prompts/answer_v1.md](prompts/answer_v1.md) – answer *only* from the sources, cite every claim, give a verbatim
  quote for every source, say clearly when the sources do not contain the answer, answer in the question's language, output JSON.
- **Fallbacks and caching:** generator chain qwen3.8-27b → gpt-oss-120b → gemini-3.5-flash; on-disk caches for every LLM call and
  every reranker score, so experiments are reproducible and cost no quota when re-run.

Everything is switchable from `RAGConfig` ([src/vikrag/pipeline.py](src/vikrag/pipeline.py)); the final configuration is
[configs/final.yaml](configs/final.yaml).

## Evaluation

**Question set** ([eval/questions.jsonl](eval/questions.jsonl)): 86 questions, dev 27 / test 59, stratified by type – fact 22,
numeric 18, course data 12, multi-source 10, slang 9, English 5, **unanswerable 10** (dormitory dogs, canteen opening hours…).
94 candidates were generated by a third model (gpt-oss-120b, neither the generator nor the judge) and reviewed one by one:
22 kept, 38 rewritten, 34 discarded; 26 more were written by hand. Gold paragraphs were extended with LLM suggestions that were
checked manually, and identical rules copied across documents form one equivalence group, so finding any copy counts as a hit.

**Metrics** ([eval/metrics.py](eval/metrics.py)): hit@k, recall@k, MRR, nDCG@10; context hit; citation precision/recall;
quote fidelity; abstention; LLM-judged correctness ([prompts/judge_correctness_v1.md](prompts/judge_correctness_v1.md));
RAG triad (groundedness, answer relevance, context relevance) ([eval/triad.py](eval/triad.py)).

### Retrieval: what each step added (test, 52 answerable questions)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/retrieval_steps-dark.svg">
  <img alt="Bar chart of hit@5 on the test split: BM25 0.69, dense 0.92, hybrid RRF baseline 0.81, hybrid with query rewriting 0.88, hybrid with reranker 0.94, final system with rewriting and reranker 0.96." src="docs/figures/retrieval_steps.svg" width="720">
</picture>

| Configuration | hit@1 | hit@5 | MRR | English hit@5 | slang hit@5 |
|---|---|---|---|---|---|
| BM25 | 0.52 | 0.69 | 0.58 | 0.00 | 0.33 |
| dense (bge-m3) | 0.79 | 0.92 | 0.85 | 1.00 | 0.83 |
| hybrid RRF (baseline) | 0.65 | 0.81 | 0.74 | 0.33 | 0.33 |
| hybrid + glossary + LLM rewrite | 0.75 | 0.89 | 0.81 | 1.00 | 0.67 |
| hybrid + bge reranker | **0.85** | 0.94 | **0.89** | 1.00 | 0.83 |
| **hybrid + both rewrites + bge reranker (final)** | 0.81 | **0.96** | 0.87 | **1.00** | **1.00** |

Note that plain hybrid search was *worse* than dense alone: BM25 is useless on English and slang questions and drags the good dense
results down in the fusion. Query rewriting and the reranker fixed that:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/by_type-dark.svg">
  <img alt="Grouped bar chart of hit@5 by question type, baseline vs final: English 0.33 to 1.00, slang 0.33 to 1.00, fact 0.87 to 0.93, numeric 0.92 to 0.92, course data 1.00 to 1.00, multi-source 0.86 to 1.00." src="docs/figures/by_type.svg" width="720">
</picture>

The English and slang groups are small (3 and 6 test questions), but the direction is the same on the full 76-question set.
Figures are generated from the stored results by [scripts/make_figures.py](scripts/make_figures.py).

### Ablations (F6)

| # | Experiment | Result | Decision |
|---|---|---|---|
| E3 | Context header on/off | hit@5 0.96 vs 0.89 (final pipeline); English 1.00 vs 0.80, slang 1.00 vs 0.78 | keep the header |
| E2 | Chunking: paragraph vs fixed 500 tokens vs recursive 1000 chars | 0.96 / 0.95 / 0.89 hit@5, but fixed windows send **3.7× more text** to the LLM and cannot be cited by paragraph | paragraph chunks |
| E9 | top-k to the LLM: 3 / 5 / 10 / 15 | correctness 0.95 / 0.96 / 0.96 / 0.95; more chunks only lower citation precision, fewer raise false refusals; no lost-in-the-middle effect up to 15 | top-5 |
| E10 | RRF k: 20 / 60 / 100 | with the reranker 0.96 / 0.96 / 0.93 hit@5 | k = 60 |
| E12 | Noise filter: absolute / relative threshold, min_keep | no change in context hit up to 0.05; higher thresholds lose gold paragraphs | 0.05, min_keep 1 |
| E8 | Cross-reference expansion (+≤2 referenced paragraphs) | context hit 0.961 → 0.974; correctness 0.949 → 0.966, nothing got worse | adopted (see caveat) |
| E11 | Generator on identical contexts | qwen3.8-27b 0.95 · gemini-3.5-flash-lite 0.95 · gpt-oss-120b 0.88 · gpt-oss-20b 0.85 (11.5% false refusals, invalid JSON) | qwen3.8-27b |

*Caveat on E8:* it did not help on the dev split in F5 and was adopted partly on test evidence, so the clean, pre-registered test
estimate of the final system remains **0.95**; 0.97 is the optimistic number.

**RAG triad** (test, reference-free): groundedness 1.00 for the final system (50 substantive answers) vs 0.99 for the baseline
(41 – it refused more often); answer relevance 0.84 vs 0.85; context relevance is low for both (0.13 / 0.12) because it is measured
per sentence and a 30-sentence context typically has 2–4 answering sentences – and it is 0.00 on unanswerable questions, as it should be.

### Known limitations

- **The reranker occasionally filters out the right paragraph.** Live example: “If I'm ill on the exam day, can I postpone the exam with
  a doctor's note, and do I lose an attempt?” – hybrid search ranked TVSZ 120. § (7) (absence must be justified within eight days)
  **first**, but the cross-encoder gave it 0.014 and it fell below the threshold, so the system answered “I don't know” rather than
  guessing. A fix (always keep the top RRF hit, or combine the two scores) would need a new pre-registered measurement, so it is documented, not patched.
- Only single questions: there is no conversation memory. Follow-up questions would need question condensation and a separate test set (out of scope).
- The evaluation set is small (59 test questions); one question is ~1.7 percentage points of correctness.
- Free API quotas (Groq ~200k tokens/day per model, Gemini daily request limits) cap the number of new questions per day; cached questions are free.

## Lessons learned

### How we worked: one developer + a coding agent

| Tool | Used for |
|---|---|
| **Claude Code** (desktop app, Code tab), model **Claude Opus 5.5** | planning, PDF analysis, all code, running experiments, the development log |
| Groq API: qwen3.8-27b, gpt-oss-20b, gpt-oss-120b | generation, query rewriting, question generation |
| Gemini API: gemini-3.5-flash-lite / flash | LLM judge, gold-label suggestions, RAG triad |
| Hugging Face Spaces (ZeroGPU), Gradio | deployment |

The agent wrote the code, ran the experiments and kept the log; I made the decisions (scope, sources, models, what to keep and what
to cut), did the things only a human can (finding the newer TVSZ, accounts, API keys, the manual grading) and reviewed the results.
The work started from the course's RAG slides: the agent turned them into a detailed plan ([TERV.md](TERV.md)), and from then on we
went phase by phase (F0–F9). Because the plan worked as a contract, the instructions themselves were short; the real effort went into
the decisions at the forks (OCR the scanned regulation or not, which experiments matter, adopt a change or not, what is out of scope).

### Key prompts: the system's own prompts

The prompts that decide how the system behaves are versioned files in [prompts/](prompts/). They are in Hungarian on purpose:
they are part of the evaluated system, and translating them would change what was measured.

- **Answer generation** ([answer_v1](prompts/answer_v1.md)) – the core of the project. Its rules, translated:
  > 1. Answer ONLY from the SOURCES below. Do not use your own background knowledge, do not guess.
  > 2. After every claim, mark its source in square brackets, e.g. [S2].
  > 3. For every source you use, give a short VERBATIM quote (exactly as in the source, at most ~25 words) that supports the claim.
  > 4. If the sources do not contain the answer, say clearly that you cannot answer from the given passages, and set "answerable" to false.
  > 5. If the sources answer only part of the question, answer that part and say what is missing.
  > 6. Be concise and exact: give numbers, deadlines and conditions precisely; say if the rule differs by programme or level.
  > 7. Answer in the language of the question.

  The output is JSON (`answerable`, `answer` with `[S1]` markers, `citations` with quotes); the code then verifies every quote and
  replaces `[S1]` with the exact citation. Rules 1, 3 and 4 are what make the 100% correct refusals and the quote check possible.
- **Query rewriting** ([query_rewrite_v1](prompts/query_rewrite_v1.md)): rewrite the student's question into one search query in the
  regulations' official Hungarian terminology – translate English, replace slang (zh → *zárthelyi dolgozat*, zv → *záróvizsga*),
  keep course codes and numbers, and do *not* change or answer the question. This is what fixed English and slang retrieval.
- **LLM judge** ([judge_correctness_v1](prompts/judge_correctness_v1.md)): correct / partial / incorrect against the reference answer,
  with a short justification; validated against manual grading (kappa 0.80).
- **Question generation** ([question_gen_v1](prompts/question_gen_v1.md)) and **RAG triad** ([triad_answer_v1](prompts/triad_answer_v1.md),
  [triad_context_v1](prompts/triad_context_v1.md)): candidate questions in several styles from a source chunk; claim-level support and
  back-generated questions for groundedness and answer relevance; sentence-level relevance for context relevance.

### What had to be done or fixed by hand

- **Sources:** I found the newer (2025) TVSZ myself – in the old PDF the paragraph numbers were drawn by Word auto-numbering and were
  *not in the text layer*, which would have made exact citations very hard.
- **Access limits:** portal.vik.bme.hu (course data sheets) returns 403 to scripts; the agent proposed a browser-like User-Agent, the agent's
  own safety check blocked it, correctly. We used the programme curricula instead.
- **Evaluation set:** about a third of the LLM-generated questions were unusable and most of the rest had to be rewritten
  (invented acronym expansions and dates, misread OCR amounts, reversed rules, questions too literal for a fair test).
- **Judge validation:** I graded 25 answers blind; this is what makes the automatic numbers trustworthy.
- **Deployment:** Hugging Face now requires PRO for Gradio Spaces on the free CPU tier (HTTP 402), so we moved to free ZeroGPU – which needed
  code changes (models on cuda at import, GPU work in a `@spaces.GPU` function, torch ≤ 2.13). Tokens and API secrets were entered by me.

### Bugs the agent introduced or hit – and how they were caught

- **Double sigmoid** on reranker scores squeezed every probability into 0.50–0.73; harmless for ranking, fatal for a threshold.
  Caught by looking at the score distribution before choosing the threshold.
- **Parser bug** found by the evaluation set: in-text references such as “45. § (2a) bekezdésében …” were taken for section headings.
- **Unstable chunk ids** (sequence numbers) shifted with every parser fix and silently invalidated gold labels → ids derived from titles.
- **Silent crash:** `cmd | tail` swallowed a segfault's exit code (a layout model inside PyMuPDF); since then every long job writes a log with its real exit code.
- **Out of memory** (8 GB laptop) when an index build ran in parallel with other model-loading jobs → one heavy job at a time.
- **Deployment:** the Hub refuses uploads under `.cache/`; SQLite connections cannot cross threads in Gradio – both found on the first live run.

### What we learned about RAG

1. **Data preparation beats tuning.** Structure-aware chunking, the context header, query rewriting and the reranker moved the numbers by
   10–15 points; top-k, RRF k and threshold tuning barely moved them.
2. **Hybrid search is not automatically better.** When one retriever is much weaker (BM25 on English/slang questions), RRF makes the result worse.
3. **Without retrieval the models hallucinate even the basics:** asked what “TVSZ” stands for at BME, all three Groq models invented an answer.
4. **Refusing is a feature.** The prompt plus the filter gave 100% correct refusals on unanswerable questions, and false refusals dropped from 15% to 2% as retrieval improved.
5. **A small dev set saturates quickly.** We fixed the selection rule before running the test split; otherwise it would have been easy to tune on the test set.
6. **Validate the judge.** Kappa 0.80 against manual grading – and the disagreements showed the judge's bias (it penalises missing details the question did not ask for).
7. **Free quotas shape the work.** Daily API limits decided how many experiments fit into a day; caching every LLM call and reranker score made
   reruns free and let interrupted runs resume. Re-generating answers from stored contexts made generator and top-k experiments cheap.
8. **Measure, then decide – and write down the caveat.** Every change to the final system came with a number; the one decision partly based on the test split (E8) is flagged as such.

## Repository layout

```
app.py                  Gradio UI (the Space runs this)
src/vikrag/             ingest (PDF/HTML parsing, chunks) · index (BM25, dense) · retrieve (hybrid, rewrite, rerank) · generate · llm client · pipeline
scripts/                fetch, OCR, build chunks/index/variants, ask (CLI), deploy_space
eval/                   question set and its construction, metrics, runners (run, ablate, context_ablation, regen, triad, judge_validation)
configs/                final.yaml and the experiment configurations
prompts/                versioned prompts
results/                every run as JSON + summary.csv
docs/NAPLO.md           development log (Hungarian)
```

## Running it

```bash
uv sync
cp .env.example .env          # GROQ_API_KEY, GEMINI_API_KEY (and HF_TOKEN for deployment)
uv run pytest
```

Build the corpus and the indexes (the raw documents are downloaded from the public sources; OCR needs Tesseract with the Hungarian model,
e.g. on Windows + MSYS2: `pacman -S mingw-w64-ucrt-x86_64-tesseract-ocr mingw-w64-ucrt-x86_64-tesseract-data-hun`; set `TESSDATA_PREFIX` if needed):

```bash
uv run python scripts/fetch.py
uv run python scripts/ocr_pdf.py
uv run python scripts/build_chunks.py   # -> data/processed/chunks.jsonl
uv run python scripts/build_index.py    # -> data/index/ (BM25 + bge-m3; ~40 min on CPU)
```

Ask and run the UI:

```bash
uv run python scripts/ask.py "How much does the third exam attempt in the same course cost?"
uv run python scripts/ask.py "Bebuktam a zh-t, mi lesz az aláírással?" --baseline   # the F3 baseline
uv run python app.py                    # http://127.0.0.1:7860
uv run python scripts/deploy_space.py   # code + index + caches -> <HF user>/kerdezd-a-tvszt (ZeroGPU)
```

Evaluation (`results/<name>.json` + `results/summary.csv`):

```bash
uv run python eval/run.py --name retrieval --split all --modes bm25 dense hybrid   # retrieval only, no LLM
uv run python eval/run.py --name answers --split test --answers                   # generation + LLM judge (uses quota)
uv run python eval/run.py --name baseline --split test --answers --cfg rewrite=none rerank="" min_score=0 crossref=0
uv run python eval/ablate.py configs/f5_shortlist.yaml --split test                # F5 retrieval ablations
```

F6 experiments:

```bash
uv run python scripts/build_variants.py noheader fixed512 recursive   # E2/E3 corpus variants (~1 h each on CPU)
uv run python eval/ablate.py configs/f6_retrieval.yaml --split all     # E2 chunking, E3 header, E10 RRF k
uv run python eval/context_ablation.py --split all                     # E8/E9/E12: what reaches the LLM (no LLM calls)
uv run python eval/regen.py --name f6_e11_gptoss120b --from results/f5_final_answers_test_qwen.json \
    --models groq:openai/gpt-oss-120b                                   # E11/E9: generation from fixed contexts
uv run python eval/triad.py results/f5_final_answers_test_qwen.json    # RAG triad (reference-free)
uv run python eval/judge_validation.py make results/baseline_answers_test.json results/f5_final_answers_test_qwen.json
uv run python eval/judge_validation.py score                           # manual grading vs judge (kappa)
```

Rebuilding the question set: `eval/build_questions.py` (candidates) → manual review (`eval/review.jsonl`, `eval/handwritten.jsonl`,
`eval/gold_additions.jsonl`) → `eval/finalize_questions.py`.
