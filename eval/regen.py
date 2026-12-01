"""Válaszgenerálás rögzített kontextusokból (F6: E9 válaszoldala, E11 generátor-összehasonlítás).

A retrieval determinisztikus, ezért nem kell újra lefuttatni: a kontextus (chunk-azonosítók listája) egy korábbi
válaszkiértékelésből (`--from results/<x>.json`) vagy a kontextus-ablációból (`--from results/f6_context_all.json
--variant top10`) jön. Így a generátorok pontosan ugyanazt a kontextust kapják, és a keresőmodelleket sem kell
betölteni. A kimenet formátuma azonos az eval/run.py válaszfutásaiéval (results/<name>.json + summary.csv sor).

    uv run python eval/regen.py --name f6_e11_gptoss120b --from results/f5_final_answers_test_qwen.json \\
        --models groq:openai/gpt-oss-120b
    uv run python eval/regen.py --name f6_e9_top10 --from results/f6_context_all.json --variant top10 \\
        --models groq:openai/gpt-oss-120b
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from datetime import datetime
from pathlib import Path

from run import RESULTS, load_questions, score_answer, summarize_answers

from vikrag.generate.answer import generate_answer
from vikrag.index.common import load_chunks
from vikrag.llm.client import DEFAULT_JUDGE

API_FAILURES = ("napi kvóta", "HTTP 429", "HTTP 5", "túl sok újrapróbálkozás", "Connection", "Timeout")


def contexts_from(path: Path, variant: str | None) -> dict[str, list[str]]:
    d = json.loads(path.read_text(encoding="utf-8"))
    if "variants" in d:  # eval/context_ablation.py kimenete
        if not variant:
            sys.exit(f"--variant kell; lehetőségek: {', '.join(d['variants'])}")
        return {r["id"]: r["ctx"] for r in d["variants"][variant]["rows"]}
    run = next(iter(d["runs"].values()))
    return {r["id"]: r["context"] for r in run["answer_rows"]}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--from", dest="src", required=True, type=Path)
    ap.add_argument("--variant")
    ap.add_argument("--split", default="test", choices=["dev", "test", "all"])
    ap.add_argument("--models", nargs="+", required=True, help="generátor(ok); egyetlen modellel nincs csendes csere")
    ap.add_argument("--judge", nargs="+", default=DEFAULT_JUDGE)
    ap.add_argument("--prompt", default="answer_v1")
    ap.add_argument("--delay", type=float, default=8.0)
    args = ap.parse_args()

    by_id = {c["chunk_id"]: c for c in load_chunks()}
    ctxs = contexts_from(args.src, args.variant)
    qs = [q for q in load_questions(args.split) if q["id"] in ctxs]
    rows = []
    for n, q in enumerate(qs, 1):
        ids = ctxs[q["id"]]
        a = generate_answer(q["question"], [by_id[i] for i in ids], args.models, args.prompt)
        if any(x in a.error for x in API_FAILURES):
            # API-hiba (kvóta/hálózat): nem pontozzuk hibás válaszként, a futás később gyorsítótárból folytatható.
            # A hibás JSON (pl. Groq HTTP 400 json_validate_failed) viszont a modell hibája: helytelen válasz.
            print(f"[{n}/{len(qs)}] {q['id']} generálási hiba, leállás: {a.error[:200]}")
            break
        print(f"[{n}/{len(qs)}]", end="")
        row, cached = score_answer(q, a, ids, {}, args.judge)
        rows.append(row)
        if not cached:
            time.sleep(args.delay)
    summ = summarize_answers(rows)
    summ["models_used"] = {m: sum(1 for r in rows if r["model"] == m) for m in sorted({r["model"] for r in rows})}
    summ["completed"] = f"{len(rows)}/{len(qs)}"
    summ["model_errors"] = sum(1 for r in rows if r["error"])  # pl. érvénytelen JSON
    out = {"name": args.name, "split": args.split, "date": datetime.now().isoformat(timespec="seconds"),
           "source": {"from": str(args.src.name), "variant": args.variant}, "models": args.models, "judge": args.judge,
           "runs": {"regen": {"answer_summary": summ, "answer_rows": rows}}}
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / f"{args.name}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    with (RESULTS / "summary.csv").open("a", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow([out["date"], args.name, args.split, f"regen:{args.variant or 'ctx'}", "", len(qs),
                                "", "", "", "", "", summ.get("correctness"), summ.get("cit_precision"), summ.get("cit_recall"),
                                summ.get("abstain_correct")])
    print(json.dumps(summ, ensure_ascii=False))
    print(f"Mentve: results/{args.name}.json")
