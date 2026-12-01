"""Referencia nélküli RAG-triád (TERV 3.4, órai dia képletei) egy már lefuttatott válaszkiértékelés sorain:

  Groundedness      G  = |V| / |S|   – a válasz állításai közül hányat támaszt alá a kontextus (LLM-bíró)
  Answer Relevance  AR = 1/n Σ sim(q, q_i) – a válaszból visszagenerált kérdések koszinusz-hasonlósága az eredetihez
                                         (bge-m3 embedding)
  Context Relevance CR = releváns mondatok / összes mondat a kontextusban (LLM-bíró, a választ NEM látja)

A G és az AR csak az érdemi (nem elutasító) válaszokon értelmes; a CR minden kérdésen számolható, a
megválaszolhatatlanokon ideálisan ~0. Bíró: egyetlen modell (alapból gemini-3.5-flash-lite), gyorsítótárazva.

    uv run python eval/triad.py results/f5_final_answers_test_qwen.json results/baseline_answers_test.json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path
from statistics import mean

from run import ROOT

from vikrag.index.common import load_chunks
from vikrag.index.dense import get_model
from vikrag.llm.client import DEFAULT_JUDGE, LLMError, chat, parse_json

P_ANSWER = (ROOT / "prompts" / "triad_answer_v1.md").read_text(encoding="utf-8")
P_CONTEXT = (ROOT / "prompts" / "triad_context_v1.md").read_text(encoding="utf-8")
SENT_RE = re.compile(r"(?<=[.!?;])\s+|\n+")


def sentences(text: str) -> list[str]:
    return [s.strip() for s in SENT_RE.split(text) if len(s.strip()) > 3]


def ask(system: str, user: str, models) -> dict | None:
    try:
        r = chat([{"role": "system", "content": system}, {"role": "user", "content": user}], models=models, json_mode=True)
        out = parse_json(r.text)
        out["_cached"] = r.cached
        return out
    except (LLMError, ValueError) as e:
        print(f"    bíró hiba: {str(e)[:150]}", file=sys.stderr)
        return None


def triad_row(row: dict, question: str, by_id: dict, models) -> dict:
    ctx = [by_id[c] for c in row["context"] if c in by_id]
    out = {"id": row["id"], "answerable_gold": row["answerable_gold"], "answered": bool(row.get("answerable_pred"))}
    # Context relevance (a választól függetlenül)
    sents = [s for c in ctx for s in sentences(c["text"])]
    numbered = "\n".join(f"[{i}] {s}" for i, s in enumerate(sents, 1))
    d = ask(P_CONTEXT, f"KÉRDÉS: {question}\n\nKONTEXTUS:\n{numbered}", models)
    cached = bool(d and d.get("_cached"))
    if d is not None and sents:
        rel = {int(x) for x in d.get("relevant", []) if str(x).isdigit() and 1 <= int(x) <= len(sents)}
        out["context_relevance"] = len(rel) / len(sents)
    out["n_sentences"] = len(sents)
    # Groundedness + answer relevance (csak érdemi válasznál)
    if out["answered"] and row.get("answer") and not row.get("error"):
        context = "\n\n".join(f"[S{i}] {c['citation']}\n{c['text']}" for i, c in enumerate(ctx, 1))
        d = ask(P_ANSWER, f"KÉRDÉS: {question}\n\nKONTEXTUS:\n{context}\n\nVÁLASZ: {row['answer']}", models)
        cached = cached and bool(d and d.get("_cached"))
        if d is not None:
            claims = [c for c in d.get("claims", []) if isinstance(c, dict)]
            if claims:
                out["groundedness"] = sum(bool(c.get("supported")) for c in claims) / len(claims)
                out["fully_grounded"] = float(out["groundedness"] == 1.0)
                out["unsupported"] = [c.get("claim") for c in claims if not c.get("supported")]
            qs = [q for q in d.get("questions", []) if isinstance(q, str) and q.strip()]
            if qs:
                emb = get_model().encode([question, *qs], normalize_embeddings=True, convert_to_numpy=True)
                out["answer_relevance"] = float((emb[1:] @ emb[0]).mean())
                out["gen_questions"] = qs
    out["_cached"] = cached
    return out


def summarize(rows: list[dict]) -> dict:
    def m(key, sel):
        v = [r[key] for r in rows if sel(r) and key in r]
        return (round(mean(v), 4), len(v)) if v else (None, 0)

    return {
        "groundedness": m("groundedness", lambda r: True),
        "answer_relevance": m("answer_relevance", lambda r: True),
        "context_relevance_answerable": m("context_relevance", lambda r: r["answerable_gold"]),
        "context_relevance_unanswerable": m("context_relevance", lambda r: not r["answerable_gold"]),
        "fully_grounded_share": m("fully_grounded", lambda r: True),
    }


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("results", nargs="+", type=Path)
    ap.add_argument("--judge", nargs="+", default=DEFAULT_JUDGE)
    ap.add_argument("--delay", type=float, default=4.0)
    args = ap.parse_args()
    by_id = {c["chunk_id"]: c for c in load_chunks()}
    qtext = {json.loads(x)["id"]: json.loads(x)["question"] for x in (ROOT / "eval" / "questions.jsonl").open(encoding="utf-8")}
    for path in args.results:
        data = json.loads(path.read_text(encoding="utf-8"))
        run = next(iter(data["runs"].values()))
        rows = []
        for n, r in enumerate(run["answer_rows"], 1):
            t = triad_row(r, qtext[r["id"]], by_id, args.judge)
            rows.append(t)
            print(f"  [{n}/{len(run['answer_rows'])}] {r['id']} G={t.get('groundedness', '-')} "
                  f"AR={round(t['answer_relevance'], 3) if 'answer_relevance' in t else '-'} "
                  f"CR={round(t['context_relevance'], 3) if 'context_relevance' in t else '-'}", flush=True)
            if not t["_cached"]:
                time.sleep(args.delay)
        summ = summarize(rows)
        out = ROOT / "results" / f"{path.stem}_triad.json"
        out.write_text(json.dumps({"source": str(path.name), "judge": args.judge, "summary": summ, "rows": rows},
                                  ensure_ascii=False, indent=1), encoding="utf-8")
        print(path.name, json.dumps(summ, ensure_ascii=False))
        print(f"Mentve: {out.relative_to(ROOT)}")
