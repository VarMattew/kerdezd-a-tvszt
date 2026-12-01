"""Az LLM-bíró validálása (TERV 3.5, a dia WikiEval-mintájára): kézi pontozás vs. bíró.

1) make: vak pontozólapot készít (eval/manual_grading.md) a megadott válaszfájlokból. A kiválasztás rétegzett:
   minden olyan válasz bekerül, amelyet a bíró nem „correct”-re értékelt (ezek a ritkák, ezekből kell a legtöbb),
   a többi hely véletlenszerű (rögzített seed) „correct” válasz. A bíró ítélete NEM szerepel a lapon; a megfeleltetés
   az eval/manual_grading_key.json-ban van.
2) A felhasználó minden tételnél kitölti az „Ítélet:” sort (helyes / részben / helytelen, vagy c / p / i).
3) score: egyezési arány, Cohen-kappa (súlyozatlan és lineárisan súlyozott), tévesztési mátrix ->
   results/f6_judge_validation.json.

    uv run python eval/judge_validation.py make results/baseline_answers_test.json results/f5_final_answers_test_qwen.json
    uv run python eval/judge_validation.py score
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SHEET = ROOT / "eval" / "manual_grading.md"
KEY = ROOT / "eval" / "manual_grading_key.json"
LABELS = ["correct", "partial", "incorrect"]
ALIASES = {"c": "correct", "helyes": "correct", "correct": "correct", "h": "correct",
           "p": "partial", "részben": "partial", "reszben": "partial", "partial": "partial", "r": "partial",
           "i": "incorrect", "helytelen": "incorrect", "incorrect": "incorrect", "x": "incorrect"}


def make(paths: list[Path], n: int, seed: int) -> None:
    qs = {json.loads(x)["id"]: json.loads(x) for x in (ROOT / "eval" / "questions.jsonl").open(encoding="utf-8")}
    pool = []
    for p in paths:
        run = next(iter(json.loads(p.read_text(encoding="utf-8"))["runs"].values()))
        pool += [(p.stem, r) for r in run["answer_rows"] if r.get("verdict")]
    rng = random.Random(seed)
    hard = [x for x in pool if x[1]["verdict"] != "correct"]
    easy = [x for x in pool if x[1]["verdict"] == "correct"]
    # egy kérdés csak egyszer szerepeljen (a két futás azonos válaszai ne duplázódjanak)
    picked, seen = [], set()
    for src, r in rng.sample(hard, len(hard)) + rng.sample(easy, len(easy)):
        if r["id"] in seen or len(picked) >= n:
            continue
        seen.add(r["id"])
        picked.append((src, r))
    rng.shuffle(picked)
    lines = ["# Kézi pontozólap – a bíró validálása", "",
             "Minden tételnél írd az **Ítélet:** után: `helyes` / `részben` / `helytelen` (vagy `c` / `p` / `i`).",
             "Szempont ugyanaz, mint a bíróé (prompts/judge_correctness_v1.md): *helyes* = a referencia lényegi információi",
             "(számok, határidők, feltételek) benne vannak és nincs ellentmondás; *részben* = fontos elem hiányzik vagy pontatlan;",
             "*helytelen* = téves, ellentmond, vagy nem válaszol. Megválaszolhatatlan kérdésnél a „nem tudom” a helyes.",
             "A hivatkozások formáját ne pontozd. A megjegyzés opcionális.", ""]
    key = []
    for i, (src, r) in enumerate(picked, 1):
        q = qs[r["id"]]
        ref = q["gold_answer"] if q["answerable"] else "A kérdés a szabályzatokból NEM megválaszolható."
        lines += [f"## {i}.", "", f"**Kérdés:** {q['question']}", "", f"**Referenciaválasz:** {ref}", "",
                  f"**Rendszer válasza:** {r['answer'] if not r.get('error') else '[HIBA] ' + r['error']}", "",
                  "**Ítélet:** ", "", "**Megjegyzés:** ", "", "---", ""]
        key.append({"item": i, "source": src, "id": r["id"], "judge": r["verdict"], "judge_reason": r.get("judge_reason", "")})
    SHEET.write_text("\n".join(lines), encoding="utf-8")
    KEY.write_text(json.dumps(key, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(picked)} tétel -> {SHEET.relative_to(ROOT)} (bíró szerint: {dict(Counter(k['judge'] for k in key))})")


def kappa(a: list[str], b: list[str], weighted: bool) -> float:
    idx = {l: i for i, l in enumerate(LABELS)}
    n, k = len(a), len(LABELS)
    w = [[abs(i - j) / (k - 1) if weighted else float(i != j) for j in range(k)] for i in range(k)]
    obs = [[0.0] * k for _ in range(k)]
    for x, y in zip(a, b):
        obs[idx[x]][idx[y]] += 1 / n
    pa = [sum(obs[i]) for i in range(k)]
    pb = [sum(obs[i][j] for i in range(k)) for j in range(k)]
    do = sum(w[i][j] * obs[i][j] for i in range(k) for j in range(k))
    de = sum(w[i][j] * pa[i] * pb[j] for i in range(k) for j in range(k))
    return 1 - do / de if de else 1.0


def score() -> None:
    key = {k["item"]: k for k in json.loads(KEY.read_text(encoding="utf-8"))}
    text = SHEET.read_text(encoding="utf-8")
    human = {}
    for m in re.finditer(r"^## (\d+)\.(.*?)(?=^## \d+\.|\Z)", text, re.M | re.S):
        v = re.search(r"\*\*Ítélet:\*\*[ \t]*([^\n]*)", m.group(2))
        word = (v.group(1).strip().strip("`*_ ").lower().split() or [""])[0] if v else ""
        if word:
            if word not in ALIASES:
                sys.exit(f"Ismeretlen ítélet a(z) {m.group(1)}. tételnél: {word!r}")
            human[int(m.group(1))] = ALIASES[word]
    items = sorted(human)
    if not items:
        sys.exit("Még egyetlen tétel sincs kitöltve.")
    h = [human[i] for i in items]
    j = [key[i]["judge"] for i in items]
    conf = {a: {b: sum(1 for x, y in zip(h, j) if x == a and y == b) for b in LABELS} for a in LABELS}
    res = {"n": len(items), "agreement": round(sum(x == y for x, y in zip(h, j)) / len(items), 4),
           "kappa": round(kappa(h, j, False), 4), "kappa_linear": round(kappa(h, j, True), 4),
           "confusion_human_rows_judge_cols": conf,
           "disagreements": [{**key[i], "human": human[i]} for i in items if human[i] != key[i]["judge"]]}
    out = ROOT / "results" / "f6_judge_validation.json"
    out.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in res.items() if k != "disagreements"}, ensure_ascii=False, indent=1))
    for d in res["disagreements"]:
        print(f"  #{d['item']} {d['id']}: kézi={d['human']} bíró={d['judge']} – {d['judge_reason'][:120]}")
    print(f"Mentve: {out.relative_to(ROOT)}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    mk = sub.add_parser("make")
    mk.add_argument("results", nargs="+", type=Path)
    mk.add_argument("-n", type=int, default=25)
    mk.add_argument("--seed", type=int, default=17)
    sub.add_parser("score")
    args = ap.parse_args()
    make(args.results, args.n, args.seed) if args.cmd == "make" else score()
