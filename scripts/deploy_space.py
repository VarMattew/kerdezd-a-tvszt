"""A végleges rendszer feltöltése egy Hugging Face Space-re (F7), egy az egyben: ugyanaz a kód, index, prompt és szótár,
amit kiértékeltünk, plusz a reranker- és LLM-gyorsítótár (a példakérdések így azonnal és API-kvóta nélkül válaszolnak).

Előfeltétel: `HF_TOKEN` (write jogú Hugging Face-token) a .env-ben vagy a környezetben. Az API-kulcsokat (GROQ_API_KEY,
GEMINI_API_KEY) ez a szkript NEM tölti fel: azokat a Space Settings → Variables and secrets oldalán kell titokként megadni.

    uv run python scripts/deploy_space.py                       # -> <a token tulajdonosa>/kerdezd-a-tvszt
    uv run python scripts/deploy_space.py --dry-run             # csak listáz
"""
from __future__ import annotations

import argparse
import os
import shutil
import sys
import tempfile
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
FILES = ["app.py", "requirements.txt", "data/glossary.yaml", "data/processed/chunks.jsonl", ".cache/rerank.sqlite"]
DIRS = ["src/vikrag", "prompts", "data/index/bm25", "data/index/dense", ".cache/llm"]
SKIP = ("__pycache__", ".pyc")


def stage(dst: Path) -> list[Path]:
    out = []
    for f in FILES:
        out.append(ROOT / f)
    for d in DIRS:
        out += [p for p in sorted((ROOT / d).rglob("*")) if p.is_file() and not any(s in str(p) for s in SKIP)]
    for p in out:
        rel = p.relative_to(ROOT).as_posix()
        # a Hub nem enged .cache/ alá feltölteni: seed_cache/-ként megy fel, az app.py induláskor visszamásolja
        t = dst / (rel.replace(".cache/", "seed_cache/", 1) if rel.startswith(".cache/") else rel)
        t.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, t)
    shutil.copy2(ROOT / "deploy" / "space_README.md", dst / "README.md")
    return out


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--space", default="kerdezd-a-tvszt", help="felhasznalo/név, vagy csak a név (a token tulajdonosáé)")
    ap.add_argument("--private", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    with tempfile.TemporaryDirectory() as tmp:
        files = stage(Path(tmp))
        size = sum(p.stat().st_size for p in files) / 1e6
        print(f"{len(files) + 1} fájl, {size:.1f} MB -> {args.space}")
        if args.dry_run:
            for p in files:
                if p.suffix != ".json" or ".cache" not in str(p):
                    print("  ", p.relative_to(ROOT))
            sys.exit(0)
        load_dotenv(ROOT / ".env")
        if not os.environ.get("HF_TOKEN"):
            sys.exit("Hiányzik a HF_TOKEN (write jogú token a .env-ben).")
        from huggingface_hub import HfApi

        api = HfApi(token=os.environ["HF_TOKEN"])
        if "/" not in args.space:  # csak a név: a token tulajdonosának névterébe
            args.space = f"{api.whoami()['name']}/{args.space}"
        url = api.create_repo(args.space, repo_type="space", space_sdk="gradio", private=args.private, exist_ok=True,
                              space_hardware="zero-a10g")  # ZeroGPU: ingyenes fiókkal is (a CPU Basic Gradio-Space PRO-hoz kötött)
        api.upload_folder(folder_path=tmp, repo_id=args.space, repo_type="space",
                          commit_message="A végleges RAG-rendszer feltöltése (F7)", delete_patterns=["src/**", "prompts/**"])
        print(f"Feltöltve: {url}")
        print("Ne felejtsd el: Settings → Variables and secrets → GROQ_API_KEY és GEMINI_API_KEY (Secret).")
