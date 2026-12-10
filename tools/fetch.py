"""Download the sources in a manifest and verify each against its pinned SHA-256.
Usage: python -I tools/fetch.py sources/manifest.json sources/raw
Downloads go to their own folder; nothing in it is executed. A hash mismatch means the publisher changed the file:
the old findings still hold for the old file, but every anchor must be re-checked before reuse."""
import hashlib
import json
import os
import sys
import urllib.request


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    manifest, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    srcs = json.load(open(manifest, encoding="utf-8"))["sources"]
    bad = 0
    for s in srcs:
        path = os.path.join(out, s["id"] + ".pdf")
        if not os.path.exists(path):
            req = urllib.request.Request(s["url"], headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=300) as r, open(path, "wb") as f:
                f.write(r.read())
        got = sha256(path)
        ok = got == s["sha256"]
        bad += not ok
        print(f"{'ok ' if ok else 'BAD'} {s['id']:<18} {got}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
