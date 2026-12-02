"""Kérdezd a TVSZ-t! (Ask the TVSZ!) – Gradio UI for the final RAG pipeline (Hugging Face Spaces, F7).

It runs exactly the pipeline we evaluated (configs/final.yaml = RAGConfig defaults):
glossary + LLM query rewriting → BM25 ∥ bge-m3 → RRF → bge-reranker-v2-m3 → noise filter → cross-reference expansion
→ answer with exact paragraph citations + quote verification.

    uv run python app.py          # locally: http://127.0.0.1:7860
"""
from __future__ import annotations

import os
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

# On the Space the reranker and LLM caches are uploaded as seed_cache/ (the Hub does not allow writing under .cache/).
if (ROOT / "seed_cache").is_dir() and not (ROOT / ".cache").exists():
    import shutil

    shutil.copytree(ROOT / "seed_cache", ROOT / ".cache")

# Hugging Face ZeroGPU: models must be moved to cuda at import time, and the GPU work runs inside a @spaces.GPU
# function. Locally (no `spaces` package) everything runs on CPU, unchanged.
try:
    import spaces

    os.environ.setdefault("VIKRAG_DEVICE", "cuda")
    gpu = spaces.GPU(duration=30)
except ImportError:
    def gpu(f):
        return f

import gradio as gr  # noqa: E402

from vikrag.generate.answer import generate_answer  # noqa: E402
from vikrag.index.dense import get_model  # noqa: E402
from vikrag.pipeline import RAG, RAGConfig  # noqa: E402
from vikrag.retrieve.query import query_variants  # noqa: E402
from vikrag.retrieve.rerank import _model as reranker_model  # noqa: E402

REPO_URL = "https://github.com/VarMattew/kerdezd-a-tvszt"
MAX_LEN = 500

# All from the evaluation set (answers are cached, so they return instantly and use no API quota).
EXAMPLES = [
    "If I have overdue tuition payments, am I allowed to enroll in a new semester, register for courses, or sign up for exams?",
    "In the BProf cooperative programme, when does the Faculty finish assigning students to companies after the spring exam period, and when are students notified?",
    "Összesen hány passzív félévem lehet alapképzésben?",
    "Késve adom le a házit, mennyit kell fizetnem érte, és meddig lehet még leadni?",
    "Használhatok ChatGPT-t a házi feladatomhoz a VIK-en?",
    "Mikor nem engednek zv-zni MSc-n?",
    "Bevihetem a kutyámat a kollégiumba?",
]

print("Loading models and indexes…", flush=True)
_t0 = time.time()
RAG_ = RAG(RAGConfig())
get_model(RAG_.retriever.dense.model_name)  # query embedder (bge-m3)
reranker_model(RAG_.reranker.name, RAG_.reranker.max_length)  # bge-reranker-v2-m3 – now, not at the first question
print(f"Ready ({time.time() - _t0:.0f} s, device: {os.environ.get('VIKRAG_DEVICE', 'cpu')}).", flush=True)


@gpu
def retrieve(q: str):
    """Embedding + hybrid search + reranking + filtering (this part gets the GPU on ZeroGPU)."""
    ranked, queries = RAG_.ranked(q)
    return ranked, queries, RAG_.context(ranked)


def esc(s: str) -> str:
    """Neutralise Markdown/HTML control characters in regulation text."""
    return re.sub(r"([\\`*_#|<>\[\]])", r"\\\1", s)


def source_link(c: dict) -> str:
    url = c.get("source_url") or ""
    if not url:
        return ""
    if url.lower().endswith(".pdf") and c.get("page_start"):
        return f"[original document, page {c['page_start']}]({url}#page={c['page_start']})"
    return f"[original document]({url})"


def render_sources(ctx) -> str:
    out = []
    for i, h in enumerate(ctx, 1):
        c = h.chunk
        tag = " · *related provision (cross-reference)*" if "crossref_of" in h.ranks else ""
        link = source_link(c)
        out.append(f"**[S{i}] {esc(c['citation'])}**{tag}  \n{esc(c.get('doc_title', ''))}"
                   + (f" · {link}" if link else "") + "\n\n> " + esc(c["text"]).replace("\n", "\n> "))
    return "\n\n---\n\n".join(out) if out else "*No source passed the relevance threshold.*"


def render_howto(queries: dict, ranked, ctx, timings: dict, model: str = "") -> str:
    names = {"orig": "original question", "gloss": "glossary expansion (slang, abbreviations)",
             "llm": "LLM rewrite (official Hungarian terminology)"}
    lines = ["**1. Query variants**", ""]
    lines += [f"- *{names.get(k, k)}:* {esc(v)}" for k, v in queries.items()]
    in_ctx = {h.chunk["chunk_id"] for h in ctx}
    lines += ["", "**2. Ranking** – BM25 and bge-m3 for every variant, RRF fusion, then bge-reranker-v2-m3 scores the top 15 "
              "candidates. Chunks with a reranker probability above 0.05 go to the LLM (at most 5), plus the paragraphs "
              "they cross-reference (at most 2).", "",
              "| # | source | BM25 ranks | dense ranks | RRF | reranker | sent to LLM |", "|---|---|---|---|---|---|---|"]
    for h in ranked:
        r = h.ranks
        bm = ", ".join(f"{k.split(':')[1] if ':' in k else 'orig'}: {v}" for k, v in r.items() if k.startswith("bm25"))
        de = ", ".join(f"{k.split(':')[1] if ':' in k else 'orig'}: {v}" for k, v in r.items() if k.startswith("dense"))
        rr = f"{r.get('rerank', '–')}. ({h.scores.get('rerank', 0):.3f})" if "rerank" in h.scores else "–"
        lines.append(f"| {r.get('rerank', '')} | {esc(h.chunk['citation'])} | {bm or '–'} | {de or '–'} | {r.get('fused', '–')} | {rr} | "
                     f"{'✅' if h.chunk['chunk_id'] in in_ctx else ''} |")
    extra = [h for h in ctx if "crossref_of" in h.ranks]
    if extra:
        lines += ["", "**3. Cross-reference expansion**", ""]
        lines += [f"- {esc(h.chunk['citation'])} ← referenced by `{h.ranks['crossref_of']}`" for h in extra]
    lines += ["", f"**Time:** retrieval {timings.get('retrieval_s', 0):.1f} s, generation {timings.get('generation_s', 0):.1f} s"
              + (f" · **model:** `{model}`" if model else "")]
    return "\n".join(lines)


def render_answer(a) -> str:
    if a.error:
        if any(x in a.error for x in ("kvóta", "429", "rate", "Rate")):
            return ("⚠️ **The free LLM API's daily quota is used up**, so no answer can be generated right now. "
                    "The sources and retrieval details below are still available; please try again later.")
        return f"⚠️ **Error while generating the answer:** {esc(a.error[:300])}"
    parts = [a.answer]
    if a.citations:
        parts += ["", "**Citations and quote verification**", ""]
        for c in a.citations:
            mark = "✅ found verbatim in the source" if c.verified else f"⚠️ does not match the source exactly ({c.quote_score:.0f}%)"
            parts.append(f"- **[{esc(c.citation)}]** „{esc(c.quote)}” – {mark}")
    return "\n".join(parts)


def ask(question: str):
    q = (question or "").strip()
    if not q:
        yield "Please enter a question.", "", ""
        return
    if len(q) > MAX_LEN:
        yield f"Questions can be at most {MAX_LEN} characters long.", "", ""
        return
    t0 = time.time()
    yield "🔎 *Searching the regulations (query rewriting, hybrid search, reranking)…*", "", ""
    query_variants(q, RAG_.config.rewrite)  # the LLM rewrite (API call) runs before the GPU slot; retrieve() then hits the cache
    ranked, queries, ctx = retrieve(q)
    timings = {"retrieval_s": time.time() - t0}
    yield "✍️ *Writing the answer from the retrieved paragraphs…*", render_sources(ctx), render_howto(queries, ranked, ctx, timings)
    t1 = time.time()
    a = generate_answer(q, [h.chunk for h in ctx], RAG_.config.models, RAG_.config.prompt)
    timings["generation_s"] = time.time() - t1
    yield render_answer(a), render_sources(ctx), render_howto(queries, ranked, ctx, timings, a.model)


INTRO = f"""# 📘 Kérdezd a TVSZ-t! – Ask the TVSZ!
Ask about the academic regulations that apply to **BME's Faculty of Electrical Engineering and Informatics (VIK)**: the Code of
Studies and Examinations (TVSZ), the fees and benefits regulation, faculty rules, final exam rules, curricula and guides – in
English, Hungarian or student slang. Every claim in the answer **cites the exact paragraph** (e.g. `[TVSZ 60. § (4)]`), and the
quotes are verified against the source text. The regulations themselves are in Hungarian; the answer follows the language of your question.

> ⚠️ Not official guidance – a university course project (BME “AI in Practice”). Always check the original regulation before
> making a decision; every answer links to its sources. Code and evaluation: [GitHub]({REPO_URL}).
"""

EVAL_MD = f"""## Evaluation
A hand-checked set of 86 questions (facts, numbers, multi-source, course data sheets, slang, English, and questions that **cannot
be answered from the regulations**), split into dev/test. The configuration was chosen on the dev split; the numbers below are
from the **test** split (59 questions). Answer correctness was scored by an LLM judge (`gemini-3.5-flash-lite`), which we
validated against 25 manually graded answers: **88% agreement, Cohen's kappa 0.80**, and in every disagreement the judge was the stricter one.

| | Baseline (BM25 + dense + RRF) | **This system** |
|---|---|---|
| retrieval hit@5 | 0.81 | **0.96** |
| answer correctness | 0.80 | **0.95** (0.97 with cross-reference expansion) |
| false “I don't know” | 15% | **0–2%** |
| correct refusal on unanswerable questions | 100% | **100%** |
| citation precision / recall | 0.82 / 0.83 | **0.88 / 0.91** |
| groundedness (RAG triad) | 0.99 | **1.00** |

**What mattered most** (ablations): structure-aware, paragraph-level chunking with a context header (+7 pp hit@5 over the
header-less variant), LLM query rewriting plus a slang glossary (English and slang questions), and the cross-encoder reranker.
Tuning top-k (3–15), the RRF k and the thresholds barely moved the numbers.

**Known limitation:** occasionally the reranker scores the correct paragraph below the threshold even though hybrid search ranked
it first; the system then answers “I don't know” instead of guessing.

Details: [development log (in Hungarian)]({REPO_URL}/blob/main/docs/NAPLO.md) · [questions]({REPO_URL}/blob/main/eval/questions.jsonl) ·
[results]({REPO_URL}/tree/main/results)

**Models:** generation `qwen3.8-27b` (Groq; fallbacks: `gpt-oss-120b`, `gemini-3.5-flash`), query rewriting `gpt-oss-20b`,
embeddings `BAAI/bge-m3`, reranking `BAAI/bge-reranker-v2-m3`. The free APIs have daily quotas; if they run out, the UI says so.
"""

with gr.Blocks(title="Kérdezd a TVSZ-t! – Ask the TVSZ!") as demo:
    gr.Markdown(INTRO)
    if not os.environ.get("GROQ_API_KEY"):
        gr.Markdown("> ❗ **`GROQ_API_KEY` is not set** – retrieval works, answer generation does not.")
    with gr.Tab("Ask"):
        with gr.Row():
            inp = gr.Textbox(label="Your question", placeholder="e.g. How many times can I retake an exam?", lines=2, max_lines=5, scale=5)
            btn = gr.Button("Ask", variant="primary", scale=1)
        gr.Examples(EXAMPLES, inputs=inp, label="Example questions (from the evaluation set)")
        out = gr.Markdown(label="Answer")
        with gr.Accordion("📄 Sources (what the model saw)", open=False):
            src = gr.Markdown()
        with gr.Accordion("🔍 How did I find it?", open=False):
            how = gr.Markdown()
        btn.click(ask, inp, [out, src, how])
        inp.submit(ask, inp, [out, src, how])
    with gr.Tab("Evaluation"):
        gr.Markdown(EVAL_MD)

demo.queue(default_concurrency_limit=1, max_size=20)

if __name__ == "__main__":
    demo.launch(theme=gr.themes.Soft())
