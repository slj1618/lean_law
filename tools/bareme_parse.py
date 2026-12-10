"""Parse the DGI's withholding schedule (BAREME IRPP_DSSI) into CSV by word position, not by text layout.

`pdftotext -layout` drifts columns by one or more rows on some pages of this PDF (the printed page is aligned), so the
rows are rebuilt from PyMuPDF word boxes: words on one baseline are joined into cells when the gap between them is
small (the thin space inside "1 500 000"), and each line is split into two blocks of seven cells.

Columns, as printed: Base mensuelle brute, IRPP, CAC, CCF (part salariale), then two more contribution columns
(1 % and 2,5 % of the base), and CRTV (the radio levy).

Usage: python -I tools/bareme_parse.py sources/raw/bareme-irpp-dssi.pdf data/bareme-irpp-dssi.csv
"""
import csv
import re
import sys

import fitz  # PyMuPDF

NUM = re.compile(r"^\d{1,3}(?: \d{3})*$")
COLS = ["base", "irpp", "cac", "ccf", "c5", "c6", "crtv"]


def cells(words, gap=4.0):
    """Join words on one line into cells; a gap wider than `gap` points starts a new cell."""
    out, cur, last_x1 = [], [], None
    for x0, _, x1, _, t in sorted(words):
        if cur and x0 - last_x1 > gap:
            out.append((cur[0][0], " ".join(w for _, w in cur)))
            cur = []
        cur.append((x0, t))
        last_x1 = x1
    if cur:
        out.append((cur[0][0], " ".join(w for _, w in cur)))
    return out


def main():
    src, dst = sys.argv[1], sys.argv[2]
    doc = fitz.open(src)
    rows, skipped = [], 0
    for page in doc:
        mid = page.rect.width / 2
        lines = {}
        for x0, y0, x1, y1, t, *_ in page.get_text("words"):
            lines.setdefault(round((y0 + y1) / 2), []).append((x0, y0, x1, y1, t))
        for y in sorted(lines):
            for block in (
                [w for w in lines[y] if w[0] < mid],
                [w for w in lines[y] if w[0] >= mid],
            ):
                cs = [t for _, t in cells([(w[0], w[1], w[2], w[3], w[4]) for w in block])]
                if len(cs) == 7 and all(NUM.match(c) for c in cs):
                    rows.append([page.number + 1] + [int(c.replace(" ", "")) for c in cs])
                elif any(NUM.match(c) for c in cs) and len(cs) >= 3:
                    skipped += 1
    rows.sort(key=lambda r: r[1])
    with open(dst, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["page"] + COLS)
        w.writerows(rows)
    print(f"{len(rows)} rows written to {dst}; {skipped} partial lines skipped")


if __name__ == "__main__":
    main()
