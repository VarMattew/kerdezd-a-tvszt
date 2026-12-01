"""Korpusz- és indexváltozatok az E2 (chunkolás) és E3 (kontextusfejléc) kísérlethez -> data/index/var_<név>/.

  noheader   – ugyanazok a bekezdésalapú chunkok, fejléc nélkül indexelve (E3)
  fixed512   – naiv, fix méretű ablakok: 500 bge-m3 token, 64 token átfedés (E2)
  recursive  – rekurzív karakteres felosztás (\\n\\n → \\n → mondat → szó), max. 1000 karakter, 100 átfedés (E2)

A fix és a rekurzív változat a dokumentumonként összefűzött chunkszövegből készül, ezért minden új chunkhoz
pontosan tudjuk, melyik eredeti chunkot milyen arányban fedi le (`covers`). A retrieval-kiértékelés ez alapján
dönti el, hogy egy új chunk tartalmazza-e a gold bekezdést (eval/ablate.py). A naiv változatoknak nincs
szerkezeti fejlécük (nincs §, fejezet), ezért fejléc nélkül indexeljük őket – a tisztességes összehasonlítási
alap tehát a `noheader` változat.

    uv run python scripts/build_variants.py noheader fixed512 recursive
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from functools import lru_cache
from pathlib import Path

from vikrag.index.bm25 import BM25Index
from vikrag.index.common import INDEX_DIR, load_chunks
from vikrag.index.dense import DEFAULT_MODEL, DenseIndex

SEP = "\n"


def doc_texts(chunks: list[dict]) -> list[tuple[dict, str, list[tuple[str, int, int]]]]:
    """Dokumentumonként: (minta-chunk, összefűzött szöveg, [(chunk_id, kezdet, vég), ...]). A dokumentumon belül
    szó szerint ismétlődő chunkszöveg csak egyszer kerül be (a ~n azonosítók többsége nem másolat, csak névütközés)."""
    docs: dict[str, list[dict]] = {}
    for c in chunks:
        docs.setdefault(c["doc_id"], []).append(c)
    out = []
    for cs in docs.values():
        parts, spans, pos, seen = [], [], 0, {}
        for c in cs:
            if c["text"] in seen:  # a másolat ugyanazt a szövegrészt fedi, mint az első példány
                spans.append((c["chunk_id"], *seen[c["text"]]))
                continue
            seen[c["text"]] = (pos, pos + len(c["text"]))
            parts.append(c["text"])
            spans.append((c["chunk_id"], pos, pos + len(c["text"])))
            pos += len(c["text"]) + len(SEP)
        out.append((cs[0], SEP.join(parts), spans))
    return out


@lru_cache(maxsize=1)
def _tokenizer():
    from transformers import AutoTokenizer

    return AutoTokenizer.from_pretrained(DEFAULT_MODEL)


def fixed_windows(text: str, size: int = 500, overlap: int = 64) -> list[tuple[int, int]]:
    offs = _tokenizer()(text, add_special_tokens=False, return_offsets_mapping=True, verbose=False)["offset_mapping"]
    wins, i = [], 0
    while i < len(offs):
        j = min(i + size, len(offs))
        wins.append((offs[i][0], offs[j - 1][1]))
        if j == len(offs):
            break
        i = j - overlap
    return wins


def recursive_windows(text: str, size: int = 1000, overlap: int = 100,
                      seps: tuple[str, ...] = ("\n\n", "\n", ". ", " ")) -> list[tuple[int, int]]:
    """A LangChain RecursiveCharacterTextSplitter logikája, karakterpozíciókkal: a szöveget a legdurvább elválasztó
    mentén darabolja, a túl hosszú darabokat a következő elválasztóval tovább bontja, majd a darabokat `size`
    karakterig összevonja; az új ablak az előző végéből legfeljebb `overlap` karaktert visz át."""

    def pieces(a: int, b: int, level: int) -> list[tuple[int, int]]:
        if b - a <= size:
            return [(a, b)]
        if level == len(seps):
            return [(x, min(x + size, b)) for x in range(a, b, size)]
        sep, res, start = seps[level], [], a
        for m in re.finditer(re.escape(sep), text[a:b]):
            end = a + m.end()
            res.extend(pieces(start, end, level + 1))
            start = end
        if start < b:
            res.extend(pieces(start, b, level + 1))
        return res

    wins, cur = [], []
    for p in pieces(0, len(text), 0):
        if cur and p[1] - cur[0][0] > size:
            wins.append((cur[0][0], cur[-1][1]))
            while cur and cur[-1][1] - cur[0][0] > overlap:  # átfedés: a végéről megtartott darabok
                cur.pop(0)
            if cur and p[1] - cur[0][0] > size:
                cur = []
        cur.append(p)
    if cur:
        wins.append((cur[0][0], cur[-1][1]))
    return wins


def make_chunks(chunks: list[dict], kind: str) -> list[dict]:
    out = []
    for proto, text, spans in doc_texts(chunks):
        wins = fixed_windows(text) if kind == "fixed512" else recursive_windows(text)
        for n, (a, b) in enumerate(wins, 1):
            body = text[a:b].strip()
            if not body:
                continue
            covers = []
            for cid, s, e in spans:
                ov = min(b, e) - max(a, s)
                if ov > 0:
                    covers.append([cid, round(ov / max(e - s, 1), 3), ov])
            out.append({
                "chunk_id": f"{kind}:{proto['doc_id']}:{n}", "doc_id": proto["doc_id"], "doc_title": proto["doc_title"],
                "doc_short": proto["doc_short"], "kind": kind, "citation": f"{proto['doc_short']} – {n}. részlet",
                "text": body, "chapter": "", "section": "", "paragraph_title": "", "crossrefs": [], "covers": covers,
            })
    return out


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("variants", nargs="+", choices=["noheader", "fixed512", "recursive"])
    ap.add_argument("--no-dense", action="store_true", help="csak a chunkok és a BM25 (gyors próba)")
    args = ap.parse_args()
    base = load_chunks()
    for v in args.variants:
        out = INDEX_DIR / f"var_{v}"
        out.mkdir(parents=True, exist_ok=True)
        chunks = base if v == "noheader" else make_chunks(base, v)
        if v != "noheader":
            with (out / "chunks.jsonl").open("w", encoding="utf-8") as f:
                for c in chunks:
                    f.write(json.dumps(c, ensure_ascii=False) + "\n")
        lens = [len(c["text"]) for c in chunks]
        meta = {"variant": v, "with_header": False, "n_chunks": len(chunks), "mean_chars": round(sum(lens) / len(lens)),
                "chunks_file": "data/processed/chunks.jsonl" if v == "noheader" else f"data/index/var_{v}/chunks.jsonl"}
        print(f"{v}: {len(chunks)} chunk, átlag {meta['mean_chars']} karakter", flush=True)
        BM25Index.build(chunks, with_header=False).save(out / "bm25")
        if not args.no_dense:
            t = time.time()
            DenseIndex.build(chunks, with_header=False, batch_size=8).save(out / "dense")
            meta["dense_build_s"] = round(time.time() - t)
            print(f"  dense kész ({meta['dense_build_s']} s)", flush=True)
        (out / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
