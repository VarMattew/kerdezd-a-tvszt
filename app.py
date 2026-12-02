"""Kérdezd a TVSZ-t! – Gradio-felület a végleges RAG-folyamathoz (Hugging Face Spaces, F7).

Ugyanaz a folyamat fut, amit kiértékeltünk (configs/final.yaml = RAGConfig alapértékei):
szótáras + LLM-es lekérdezés-átírás → BM25 ∥ bge-m3 → RRF → bge-reranker-v2-m3 → zajszűrés → kereszthivatkozás-bővítés
→ válasz pontos hivatkozással + idézet-ellenőrzés.

    uv run python app.py          # helyben: http://127.0.0.1:7860
"""
from __future__ import annotations

import os
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

# A Space-re a reranker- és LLM-gyorsítótár seed_cache/ néven kerül fel (a Hub nem enged .cache/ alá írni).
if (ROOT / "seed_cache").is_dir() and not (ROOT / ".cache").exists():
    import shutil

    shutil.copytree(ROOT / "seed_cache", ROOT / ".cache")

# Hugging Face ZeroGPU: a modelleket a modul betöltésekor kell a cuda-ra tenni, a GPU-t használó lépés pedig
# @spaces.GPU-függvényben fut. Helyben (nincs `spaces` csomag) minden CPU-n fut, változatlanul.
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

EXAMPLES = [
    "Összesen hány passzív félévem lehet alapképzésben?",
    "Késve adom le a házit, mennyit kell fizetnem érte, és meddig lehet még leadni?",
    "Használhatok ChatGPT-t a házi feladatomhoz a VIK-en?",
    "Mikor nem engednek zv-zni MSc-n?",
    "Hány kredites a Rendszerelmélet (VIHVAD00) mérnökinfón, és mikor hirdetik meg?",
    "If I have overdue tuition payments, am I allowed to enroll in a new semester, register for courses, or sign up for exams?",
    "Bevihetem a kutyámat a kollégiumba?",
]

print("Modellek és indexek betöltése…", flush=True)
_t0 = time.time()
RAG_ = RAG(RAGConfig())
get_model(RAG_.retriever.dense.model_name)  # a kérdések beágyazója (bge-m3)
reranker_model(RAG_.reranker.name, RAG_.reranker.max_length)  # bge-reranker-v2-m3 – most, nem az első kérdésnél
print(f"Kész ({time.time() - _t0:.0f} s, eszköz: {os.environ.get('VIKRAG_DEVICE', 'cpu')}).", flush=True)


@gpu
def retrieve(q: str):
    """Beágyazás + hibrid keresés + újrarangsorolás + szűrés (ZeroGPU-n ez kap GPU-t)."""
    ranked, queries = RAG_.ranked(q)
    return ranked, queries, RAG_.context(ranked)


def esc(s: str) -> str:
    """Markdown/HTML-vezérlőkarakterek semlegesítése a szabályzatszövegben."""
    return re.sub(r"([\\`*_#|<>\[\]])", r"\\\1", s)


def source_link(c: dict) -> str:
    url = c.get("source_url") or ""
    if not url:
        return ""
    if url.lower().endswith(".pdf") and c.get("page_start"):
        return f"[eredeti dokumentum, {c['page_start']}. oldal]({url}#page={c['page_start']})"
    return f"[eredeti dokumentum]({url})"


def render_sources(ctx) -> str:
    out = []
    for i, h in enumerate(ctx, 1):
        c = h.chunk
        tag = " · *kapcsolódó rendelkezés (kereszthivatkozás)*" if "crossref_of" in h.ranks else ""
        link = source_link(c)
        out.append(f"**[S{i}] {esc(c['citation'])}**{tag}  \n{esc(c.get('doc_title', ''))}"
                   + (f" · {link}" if link else "") + "\n\n> " + esc(c["text"]).replace("\n", "\n> "))
    return "\n\n---\n\n".join(out) if out else "*Nincs a küszöböt meghaladó forrás.*"


def render_howto(queries: dict, ranked, ctx, timings: dict, model: str = "") -> str:
    names = {"orig": "eredeti kérdés", "gloss": "szótáras bővítés (szleng, rövidítések)", "llm": "LLM-átírás (hivatalos szóhasználat)"}
    lines = ["**1. Lekérdezés-változatok**", ""]
    lines += [f"- *{names.get(k, k)}:* {esc(v)}" for k, v in queries.items()]
    in_ctx = {h.chunk["chunk_id"] for h in ctx}
    lines += ["", "**2. Rangsorolás** – BM25 és bge-m3 minden változatra, RRF-fúzió, majd a bge-reranker-v2-m3 az első 15 jelöltet "
              "pontozza. Az LLM elé a 0,05 feletti reranker-valószínűségű chunkok kerülnek (legfeljebb 5), "
              "kiegészítve a bennük hivatkozott bekezdésekkel (legfeljebb 2).", "",
              "| # | forrás | BM25-rangok | dense-rangok | RRF | reranker | az LLM elé került |", "|---|---|---|---|---|---|---|"]
    for h in ranked:
        r = h.ranks
        bm = ", ".join(f"{k.split(':')[1] if ':' in k else 'orig'}: {v}" for k, v in r.items() if k.startswith("bm25"))
        de = ", ".join(f"{k.split(':')[1] if ':' in k else 'orig'}: {v}" for k, v in r.items() if k.startswith("dense"))
        rr = f"{r.get('rerank', '–')}. ({h.scores.get('rerank', 0):.3f})" if "rerank" in h.scores else "–"
        lines.append(f"| {r.get('rerank', '')} | {esc(h.chunk['citation'])} | {bm or '–'} | {de or '–'} | {r.get('fused', '–')} | {rr} | "
                     f"{'✅' if h.chunk['chunk_id'] in in_ctx else ''} |")
    extra = [h for h in ctx if "crossref_of" in h.ranks]
    if extra:
        lines += ["", "**3. Kereszthivatkozás-bővítés**", ""]
        lines += [f"- {esc(h.chunk['citation'])} ← hivatkozza: `{h.ranks['crossref_of']}`" for h in extra]
    lines += ["", f"**Idő:** keresés {timings.get('retrieval_s', 0):.1f} s, generálás {timings.get('generation_s', 0):.1f} s"
              + (f" · **modell:** `{model}`" if model else "")]
    return "\n".join(lines)


def render_answer(a) -> str:
    if a.error:
        if any(x in a.error for x in ("kvóta", "429", "rate", "Rate")):
            return ("⚠️ **Elfogyott az ingyenes LLM-API napi kerete**, ezért most nem tudok választ generálni. "
                    "A források és a keresés részletei lent így is megtekinthetők; kérlek, próbáld újra később.")
        return f"⚠️ **Hiba a válasz generálásakor:** {esc(a.error[:300])}"
    parts = [a.answer]
    if a.citations:
        parts += ["", "**Hivatkozások és idézet-ellenőrzés**", ""]
        for c in a.citations:
            mark = "✅ szó szerint megtalálható a forrásban" if c.verified else f"⚠️ nem egyezik pontosan a forrással ({c.quote_score:.0f}%)"
            parts.append(f"- **[{esc(c.citation)}]** „{esc(c.quote)}” – {mark}")
    return "\n".join(parts)


def ask(question: str):
    q = (question or "").strip()
    if not q:
        yield "Írj be egy kérdést!", "", ""
        return
    if len(q) > MAX_LEN:
        yield f"A kérdés legfeljebb {MAX_LEN} karakter lehet.", "", ""
        return
    t0 = time.time()
    yield "🔎 *Keresés a szabályzatokban (lekérdezés-átírás, hibrid keresés, újrarangsorolás)…*", "", ""
    query_variants(q, RAG_.config.rewrite)  # az LLM-átírás (API-hívás) a GPU-foglalás előtt; a retrieve már gyorsítótárból kapja
    ranked, queries, ctx = retrieve(q)
    timings = {"retrieval_s": time.time() - t0}
    yield "✍️ *Válasz írása a megtalált bekezdések alapján…*", render_sources(ctx), render_howto(queries, ranked, ctx, timings)
    t1 = time.time()
    a = generate_answer(q, [h.chunk for h in ctx], RAG_.config.models, RAG_.config.prompt)
    timings["generation_s"] = time.time() - t1
    yield render_answer(a), render_sources(ctx), render_howto(queries, ranked, ctx, timings, a.model)


INTRO = f"""# 📘 Kérdezd a TVSZ-t!
Kérdezz a **BME VIK-re érvényes** tanulmányi szabályzatokról (TVSZ, Térítési és juttatási szabályzat, kari szabályzatok,
záróvizsga-rend, mintatantervek, tájékoztatók) – magyarul, angolul vagy hallgatói szlengben. A válasz minden állítása
**a pontos bekezdésre hivatkozik** (pl. `[TVSZ 60. § (4)]`), az idézeteket a rendszer a forrásszövegben ellenőrzi.

> ⚠️ Nem hivatalos tájékoztatás, egyetemi kurzusprojekt (BME „AI in Practice”). Döntés előtt mindig ellenőrizd az eredeti
> szabályzatot – a források linkje minden válasz alatt ott van. Kód és kiértékelés: [GitHub]({REPO_URL}).
"""

EVAL_MD = f"""## Kiértékelés
86 kérdéses, kézzel ellenőrzött halmaz (tény, számadat, több forrást igénylő, tárgyadatlap, szleng, angol és **a szabályzatokból
nem megválaszolható** kérdések), dev/test felosztással. A konfigurációt a dev halmazon választottuk, a számok a **test** halmazról
(59 kérdés) valók. A válaszok helyességét LLM-bíró (`gemini-3.5-flash-lite`) pontozta, a bírót 25 kézzel pontozott válaszon
validáltuk: **88% egyezés, Cohen-kappa 0,80**, és minden eltérésnél a bíró volt a szigorúbb.

| | Baseline (BM25 + dense + RRF) | **Ez a rendszer** |
|---|---|---|
| retrieval hit@5 | 0,81 | **0,96** |
| válaszhelyesség | 0,80 | **0,95** (kereszthivatkozás-bővítéssel 0,97) |
| téves „nem tudom” | 15% | **0–2%** |
| megválaszolhatatlan kérdésre helyes elutasítás | 100% | **100%** |
| hivatkozási precizitás / felidézés | 0,82 / 0,83 | **0,88 / 0,91** |
| groundedness (RAG-triád) | 0,99 | **1,00** |

**Mi számított a legtöbbet** (ablációk): szerkezetfelismerő, bekezdésszintű chunkolás kontextusfejléccel (+7 pp hit@5 a fejléc
nélküli változathoz képest), LLM-es lekérdezés-átírás és szleng-szótár (angol és szlenges kérdések), valamint a cross-encoder
reranker. A top-k (3–15), az RRF k és a küszöbök finomhangolása alig mozdított a számokon.

Részletek: [fejlesztési napló]({REPO_URL}/blob/main/docs/NAPLO.md) · [terv]({REPO_URL}/blob/main/TERV.md) ·
[kérdések]({REPO_URL}/blob/main/eval/questions.jsonl) · [eredmények]({REPO_URL}/tree/main/results)

**Modellek:** generálás `qwen3.8-27b` (Groq; tartalék: `gpt-oss-120b`, `gemini-3.5-flash`), lekérdezés-átírás `gpt-oss-20b`,
beágyazás `BAAI/bge-m3`, újrarangsorolás `BAAI/bge-reranker-v2-m3`. Az ingyenes API-k napi kerete korlátos: ha elfogy, a felület jelzi.
"""

with gr.Blocks(title="Kérdezd a TVSZ-t!") as demo:
    gr.Markdown(INTRO)
    if not os.environ.get("GROQ_API_KEY"):
        gr.Markdown("> ❗ **A `GROQ_API_KEY` nincs beállítva** – a keresés működik, a válaszgenerálás nem.")
    with gr.Tab("Kérdezz"):
        with gr.Row():
            inp = gr.Textbox(label="Kérdésed", placeholder="pl. Hányszor vizsgázhatok egy tárgyból?", lines=2, max_lines=5, scale=5)
            btn = gr.Button("Kérdezd!", variant="primary", scale=1)
        gr.Examples(EXAMPLES, inputs=inp, label="Példakérdések (a kiértékelő halmazból)")
        out = gr.Markdown(label="Válasz")
        with gr.Accordion("📄 Források (amit a modell látott)", open=False):
            src = gr.Markdown()
        with gr.Accordion("🔍 Hogyan találtam meg?", open=False):
            how = gr.Markdown()
        btn.click(ask, inp, [out, src, how])
        inp.submit(ask, inp, [out, src, how])
    with gr.Tab("Kiértékelés"):
        gr.Markdown(EVAL_MD)

demo.queue(default_concurrency_limit=1, max_size=20)

if __name__ == "__main__":
    demo.launch(theme=gr.themes.Soft())
