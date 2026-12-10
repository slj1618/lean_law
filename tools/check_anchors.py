"""Check every encoding in encodings/ against its pinned source PDFs.

For each reading (one per language) of each encoding file:
  1. every quote appears verbatim on the anchored pages (whitespace and typographic quotes/dashes normalised);
  2. every number the encoding uses appears among the numbers printed on those pages (amounts written in words are
     listed under "in_words" and must appear in a quote instead);
  3. bands and brackets are contiguous: each starts one franc after the previous one ends.

This does not prove an encoding right (a number can be on the page and still be misplaced); it catches the common
slips: a typo, a value from the wrong page, a quote that is not in the text.

Usage: python -I tools/check_anchors.py [encodings/cm/payroll]
Needs the PDFs in sources/raw (python -I tools/fetch.py sources/manifest.json sources/raw).
"""
import json
import re
import sys
import unicodedata
from decimal import Decimal
from pathlib import Path

import fitz  # PyMuPDF

ROOT = Path(__file__).resolve().parent.parent
TYPO = {"’": "'", "‘": "'", "“": '"', "”": '"', "–": "-", "—": "-", "…": "...",
        " ": " ", " ": " ", " ": " "}
GROUPED = re.compile(r"(?<![\d])\d{1,3}(?:(?:, ?|[ .])\d{3})+(?![\d])")
PLAIN = re.compile(r"(?<![\d])\d+(?:[.,]\d{1,2})?(?![\d])")


def norm(text):
    text = unicodedata.normalize("NFC", text)
    for a, b in TYPO.items():
        text = text.replace(a, b)
    return re.sub(r"\s+", " ", text).strip()


def numbers(text):
    """Every number printed in `text`: grouped thousands ("2 000 000", "4,800,000", "750.000", "2, 000,000") and plain
    integers or decimals ("62000", "2,8", "4.2"). Permissive on purpose: it only has to contain the true values."""
    out = set()
    for m in GROUPED.finditer(text):
        out.add(Decimal(re.sub(r"[ ,.]", "", m.group())))
    for m in PLAIN.finditer(text):
        out.add(Decimal(m.group().replace(",", ".")))
    return out


def used_numbers(reading):
    """(name, value) for every number the reading's encoding uses."""
    out = []
    skip = set(reading.get("in_words", {}))
    for k, v in reading.get("params", {}).items():
        if k in skip:
            continue
        if k == "bands":
            for i, b in enumerate(v):
                out += [(f"bands[{i}].{f}", b[f]) for f in ("from", "to", "rate_pct", "base") if f in b]
        else:
            out.append((k, v))
    for key in ("bands", "brackets"):
        for i, b in enumerate(reading.get(key, [])):
            out += [(f"{key}[{i}].{f}", b[f]) for f in ("from", "to", "above", "amount", "rate_pct") if f in b]
    return [(n, Decimal(str(v))) for n, v in out]


def contiguity(rows, label):
    errs = []
    for a, b in zip(rows, rows[1:]):
        end = a.get("to")
        if end is None:
            errs.append(f"{label}: a band after an open-ended band")
        elif "above" in b and b["above"] != end:
            errs.append(f"{label}: 'above {b['above']}' does not follow a band ending at {end}")
        elif "from" in b and b["from"] != end + 1:
            errs.append(f"{label}: band from {b['from']} does not follow a band ending at {end}")
    return errs


def main():
    folder = ROOT / (sys.argv[1] if len(sys.argv) > 1 else "encodings/cm/payroll")
    manifest = {s["id"]: s for s in json.load(open(ROOT / "sources/manifest.json", encoding="utf-8"))["sources"]}
    docs, failures, checked = {}, [], 0
    for path in sorted(folder.glob("*.json")):
        enc = json.load(open(path, encoding="utf-8"))
        for lang, r in enc["readings"].items():
            if r is None:
                if not enc.get(f"{lang}_missing"):
                    failures.append(f"{path.name} [{lang}]: no reading and no '{lang}_missing' explanation")
                continue
            label = f"{path.name} [{lang}] {r['source']} p. {', '.join(map(str, r['pages']))}"
            if r["source"] not in manifest:
                failures.append(f"{label}: source not in manifest")
                continue
            if r["source"] not in docs:
                docs[r["source"]] = fitz.open(ROOT / "sources/raw" / f"{r['source']}.pdf")
            text = norm(" ".join(docs[r["source"]][p - 1].get_text("text") for p in r["pages"]))
            nums = numbers(text)
            quotes = [norm(q) for q in r.get("quotes", [])]
            for q in quotes:
                checked += 1
                if q not in text:
                    failures.append(f"{label}: quote not found: « {q} »")
            for name, phrase in r.get("in_words", {}).items():
                checked += 1
                if not any(norm(phrase) in q for q in quotes):
                    failures.append(f"{label}: {name} given in words, but « {phrase} » is in no quote")
            for name, v in used_numbers(r):
                checked += 1
                if v not in nums:
                    failures.append(f"{label}: {name} = {v} is not printed on the anchored pages")
            for key in ("bands", "brackets"):
                if key in r:
                    failures += contiguity(r[key], f"{label} {key}")
            if "params" in r and "bands" in r["params"]:
                failures += contiguity(r["params"]["bands"], f"{label} note bands")
    for f in failures:
        print("FAIL", f)
    print(f"{checked} checks, {len(failures)} failures")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
