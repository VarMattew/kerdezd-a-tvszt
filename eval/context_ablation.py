"""Kontextusszintű abláció (F6: E9 top-k, E12 zajszűrés) LLM-hívás nélkül: a végső konfiguráció rangsorát
(átírás + hibrid + bge-reranker, gyorsítótárból) egyszer kiszámoljuk, majd minden szűrő-/top-k-változatra megnézzük,
mi kerülne ténylegesen az LLM elé:

  ctx_hit     – van-e gold egység a kontextusban (a válasz esélye ezen múlik)
  ctx_recall  – a gold egységek hányad része van bent (több forrásos kérdéseknél számít)
  n_chunks / chars – a kontextus mérete (költség, zaj, lost in the middle)
  unans_chars – a megválaszolhatatlan kérdéseken átadott szöveg (itt minden chunk zaj)

    uv run python eval/context_ablation.py --split all
"""
from __future__ import annotations

import argparse
import json
import sys
from dataclasses import replace
from datetime import datetime
from pathlib import Path
from statistics import mean

from metrics import _key_fn
from run import RESULTS, load_questions

from vikrag.pipeline import RAG, RAGConfig

VARIANTS = {
    # E9: top-k szűrő nélkül
    "top3": dict(top_k=3, min_score=0.0),
    "top5": dict(top_k=5, min_score=0.0),
    "top10": dict(top_k=10, min_score=0.0),
    "top15": dict(top_k=15, min_score=0.0),
    # E12: abszolút küszöb × min_keep (top-5-ből)
    "abs0.02": dict(min_score=0.02),
    "abs0.05 (végleges)": dict(min_score=0.05),
    "abs0.05 keep2": dict(min_score=0.05, min_keep=2),
    "abs0.05 keep3": dict(min_score=0.05, min_keep=3),
    "abs0.10": dict(min_score=0.10),
    "abs0.20": dict(min_score=0.20),
    "abs0.10 keep2": dict(min_score=0.10, min_keep=2),
    # E12: relatív küszöb (a legjobb pontszám arányában)
    "rel0.05": dict(min_score=0.0, rel_score=0.05),
    "rel0.10": dict(min_score=0.0, rel_score=0.10),
    "rel0.20": dict(min_score=0.0, rel_score=0.20),
    "rel0.10 keep2": dict(min_score=0.0, rel_score=0.10, min_keep=2),
    # E12 + E9: tágabb jelöltkör szűréssel
    "top10 abs0.05 keep2": dict(top_k=10, min_score=0.05, min_keep=2),
    # E8: kereszthivatkozás-bővítés a végleges szűrt kontextushoz
    "abs0.05 + crossref2": dict(crossref=2),
    "abs0.05 + crossref4": dict(crossref=4),
}


def evaluate(base: RAG, qs: list[dict]) -> dict:
    # A végleges konfiguráció F6 óta crossref=2; a változatok alapértéke a nélküle mért (F5-ös) kontextus.
    ranked = {q["id"]: base.ranked(q["question"], k=15)[0] for q in qs}
    out = {}
    for name, ov in VARIANTS.items():
        rag = RAG(replace(base.config, **{"crossref": 0, **ov}), retriever=base.retriever)
        rows = []
        for q in qs:
            ctx = rag.context(ranked[q["id"]][: rag.config.top_k])
            row = {"id": q["id"], "answerable": q["answerable"], "n": len(ctx), "chars": sum(len(h.chunk["text"]) for h in ctx),
                   "ctx": [h.chunk["chunk_id"] for h in ctx]}
            if q["answerable"]:
                f = _key_fn("chunk", q["groups"])
                g = {f(x) for x in q["gold_chunk_ids"]}
                got = {f(x) for x in row["ctx"]} & g
                row.update(hit=float(bool(got)), recall=len(got) / len(g))
            rows.append(row)
        a = [r for r in rows if r["answerable"]]
        u = [r for r in rows if not r["answerable"]]
        out[name] = {"config": ov, "ctx_hit": round(mean(r["hit"] for r in a), 4), "ctx_recall": round(mean(r["recall"] for r in a), 4),
                     "n_chunks": round(mean(r["n"] for r in rows), 2), "chars": round(mean(r["chars"] for r in rows)),
                     "unans_chars": round(mean(r["chars"] for r in u)) if u else None, "rows": rows}
    return out


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", default="all", choices=["dev", "test", "all"])
    args = ap.parse_args()
    qs = load_questions(args.split)
    res = evaluate(RAG(RAGConfig()), qs)
    print("| változat | ctx_hit | ctx_recall | chunk/kérdés | karakter/kérdés | karakter (megv.-tlan) |\n|---|---|---|---|---|---|")
    for name, r in res.items():
        print(f"| {name} | {r['ctx_hit']:.3f} | {r['ctx_recall']:.3f} | {r['n_chunks']:.2f} | {r['chars']} | {r['unans_chars']} |")
    RESULTS.mkdir(exist_ok=True)
    path = RESULTS / f"f6_context_{args.split}.json"
    path.write_text(json.dumps({"split": args.split, "date": datetime.now().isoformat(timespec="seconds"), "variants": res},
                               ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Mentve: {path.relative_to(RESULTS.parent)}")
