"""Print context around regex matches in extracted PDF text.
Usage: python -I ctx.py <file> <regex> [after=20] [before=0] [max=5]
Decodes UTF-8, falling back to cp1252 per line, so accents print correctly."""
import re
import sys


def load(path):
    out = []
    with open(path, "rb") as f:
        for raw in f.read().split(b"\n"):
            try:
                out.append(raw.decode("utf-8"))
            except UnicodeDecodeError:
                out.append(raw.decode("cp1252", errors="replace"))
    return out


def main():
    path, pat = sys.argv[1], sys.argv[2]
    after = int(sys.argv[3]) if len(sys.argv) > 3 else 20
    before = int(sys.argv[4]) if len(sys.argv) > 4 else 0
    mx = int(sys.argv[5]) if len(sys.argv) > 5 else 5
    lines = load(path)
    rx = re.compile(pat, re.I)
    hits = [i for i, l in enumerate(lines) if rx.search(l)]
    print(f"# {len(hits)} matches for /{pat}/")
    for i in hits[:mx]:
        print(f"--- line {i + 1}")
        for j in range(max(0, i - before), min(len(lines), i + after + 1)):
            print(lines[j].replace("\f", "").rstrip()[:170])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
