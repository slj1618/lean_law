"""Generate LeanLaw/Cm/Encoded.lean from encodings/cm/payroll/*.json.

For each provision it emits one Lean definition per language reading (suffix FR / EN), in the scaled integer units of
LeanLaw/Cm/Payroll.lean, and two kinds of theorem:

* `<id>_fr_en`: the French and English readings agree (for every salary, where the rule is a function); or, when they
  differ, `<id>_fr_ne_en`: a salary at which they differ, found here and checked by `decide`.
* `<id>_used`: the definition Payroll.lean's theorems are about equals the encoded French reading.

So `lake build` fails if an encoding changes and Payroll.lean no longer matches it, and the French/English comparison
is part of the build rather than a claim in a note. The arithmetic turning rates into scaled coefficients is done here
with exact fractions and checked to be integral.

Usage: python -I tools/gen_lean.py           write LeanLaw/Cm/Encoded.lean
       python -I tools/gen_lean.py --check   exit 1 if the file is out of date
"""
import json
import sys
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENC = ROOT / "encodings/cm/payroll"
OUT = ROOT / "LeanLaw/Cm/Encoded.lean"
LANGS = {"fr": "FR", "en": "EN"}


def q(x):
    """Exact fraction of a JSON number or decimal string ("4.2")."""
    return F(str(x))


def whole(x, what):
    x = F(x)
    if x.denominator != 1:
        raise SystemExit(f"{what}: {x} is not a whole number in the scaled units")
    return int(x)


def lit(n):
    return f"({n})" if n < 0 else str(n)


def anchor(r):
    return f"{r['source']} p. {', '.join(map(str, r['pages']))}"


# ---- definitions -------------------------------------------------------------------------------------------------

def bands_def(name, bands, doc):
    """Flat amount by band; zero below the first band."""
    parts = []
    if "from" in bands[0] and bands[0]["from"] > 0:
        parts.append(f"if s < {bands[0]['from']} then 0")
    for b in bands:
        if "to" in b:
            parts.append(f"if s ≤ {b['to']} then {b['amount']}")
    last = bands[-1]
    tail = str(last["amount"]) if ("above" in last or "to" not in last) else "0"
    body = "\n  else ".join(parts) + f"\n  else {tail}"
    return f"/-- {doc} -/\ndef {name} (s : Int) : Int :=\n  {body}\n"


def brackets_def(name, brackets, doc):
    """Marginal scale on annual taxable income x 1 000; result annual tax x 100 000 (as `Payroll.tax69`)."""
    parts, base, lower = ["if x ≤ 0 then 0"], 0, 0
    for b in brackets:
        rate = whole(q(b["rate_pct"]), f"{name} rate")
        expr = f"{rate} * x" if lower == 0 else f"{base} + {rate} * (x - {lower * 1000})"
        if "to" in b:
            parts.append(f"if x ≤ {b['to'] * 1000} then {expr}")
            base += rate * (b["to"] - lower) * 1000
            lower = b["to"]
        else:
            last = expr
    body = "\n  else ".join(parts) + f"\n  else {last}"
    return f"/-- {doc} -/\ndef {name} (x : Int) : Int :=\n  {body}\n"


def note_def(name, p, doc):
    """The DGI note's monthly formula, x 100 000 (as `Payroll.noteMonthly5`)."""
    e, c = q(p["expenses_pct"]), q(p["cnps_pct"])
    b1 = p["bands"][0]
    r1 = q(b1["rate_pct"])
    # (e/100 s - c/100 min(s,cap) - A) * r1/100, times 100 000
    k_s, k_m, k_a = (whole(1000 * r1 * e / 100, "note s"), whole(1000 * r1 * c / 100, "note cnps"),
                     whole(1000 * r1 * q(p["abatement_per_month"]), "note abatement"))
    parts = [f"if s ≤ {p['exempt_up_to']} then 0",
             f"if s ≤ {b1['to']} then {k_s} * s - {k_m} * min s {p['cnps_cap']} - {k_a}"]
    for b in p["bands"][1:]:
        k = whole(1000 * q(b["rate_pct"]) * e / 100, "note band")
        expr = f"{b['base'] * 100000} + {k} * (s - {b['from'] - 1})"
        parts.append(f"if s ≤ {b['to']} then {expr}" if "to" in b else expr)
    body = "\n  else ".join(parts[:-1]) + f"\n  else {parts[-1]}"
    return f"/-- {doc} -/\ndef {name} (s : Int) : Int :=\n  {body}\n"


# ---- comparison --------------------------------------------------------------------------------------------------

def py_bands(bands):
    def f(s):
        if "from" in bands[0] and s < bands[0]["from"]:
            return 0
        for b in bands:
            if "to" in b and s <= b["to"]:
                return b["amount"]
        return bands[-1]["amount"] if "to" not in bands[-1] else 0
    return f


def edges(rows):
    pts = set()
    for b in rows:
        for k in ("from", "to", "above"):
            if k in b:
                pts |= {b[k] - 1, b[k], b[k] + 1}
    return sorted(pts)


def witness(f_fr, f_en, pts):
    for s in pts:
        if f_fr(s) != f_en(s):
            return s
    return None


def fn_theorem(tid, nfr, nen, var, wit):
    if wit is None:
        return (f"theorem {tid}_fr_en ({var} : Int) : {nfr} {var} = {nen} {var} := by\n"
                f"  unfold {nfr} {nen}\n  repeat' split\n  all_goals omega\n")
    return (f"/-- The readings differ, e.g. at {wit}. -/\n"
            f"theorem {tid}_fr_ne_en : {nfr} {lit(wit)} ≠ {nen} {lit(wit)} := by decide\n")


def used_theorem(tid, payroll_name, nfr, var):
    return (f"theorem {tid}_used ({var} : Int) : {payroll_name} {var} = {nfr} {var} := by\n"
            f"  unfold {payroll_name} {nfr}\n  repeat' split\n  all_goals omega\n")


# ---- main --------------------------------------------------------------------------------------------------------

def generate():
    encs = {p.stem: json.load(open(p, encoding="utf-8")) for p in sorted(ENC.glob("*.json"))}
    out = ["import LeanLaw.Cm.Payroll", "",
           "/-! Generated by `tools/gen_lean.py` from `encodings/cm/payroll/*.json`. Do not edit: edit the encodings and",
           "regenerate. Each definition is one language's literal reading of the cited text; the `_fr_en` theorems compare",
           "the readings, the `_used` theorems tie `LeanLaw.Cm.Payroll` to the French reading. -/", "",
           "namespace LeanLaw.Cm.Encoded", "", "open LeanLaw.Cm.Payroll", ""]
    summary = []
    params = {lang: {} for lang in LANGS}

    def doc(enc, r):
        return f"{enc['cite']}: {enc['title']} ({anchor(r)})."

    # simple parameters
    pdefs = {"irpp-abatement": [("abatementPerYear", "abatement_per_year", 1)],
             "irpp-expenses": [("expensesBp", "rate_pct", 100), ("expensesCapPerYear", "cap_per_year", 1)],
             "cac": [("cacBp", "rate_pct", 100)],
             "cfc": [("cfcBp", "employee_rate_pct", 100), ("cfcRound", "base_rounded_down_to", 1)],
             "cnps-pension": [("cnpsBp", "employee_rate_pct", 100), ("cnpsCeiling", "ceiling_per_month", 1)]}
    for eid, defs in pdefs.items():
        enc = encs[eid]
        out.append(f"/-! ### {eid}: {enc['cite']} -/\n")
        for lang, suf in LANGS.items():
            r = enc["readings"][lang]
            if r is None:
                out.append(f"-- {suf}: no reading. {enc[f'{lang}_missing']}\n")
                continue
            for lname, key, scale in defs:
                v = whole(q(r["params"][key]) * scale, f"{eid} {key}")
                params[lang][lname] = v
                unit = " (basis points)" if scale == 100 else ""
                out.append(f"/-- {key}{unit}: {doc(enc, r)} -/\ndef {lname}{suf} : Int := {v}\n")
        if all(enc["readings"][l] is not None for l in LANGS):
            names = [d[0] for d in defs]
            same = all(params["fr"][n] == params["en"][n] for n in names)
            eqs = " ∧ ".join(f"{n}FR {'=' if same else '≠'} {n}EN" if same else f"{n}FR = {n}EN" for n in names)
            if same:
                out.append(f"theorem {eid.replace('-', '_')}_fr_en : {eqs} := by decide\n")
            else:
                diff = [n for n in names if params["fr"][n] != params["en"][n]]
                out.append(f"theorem {eid.replace('-', '_')}_fr_ne_en : " + " ∧ ".join(f"{n}FR ≠ {n}EN" for n in diff)
                           + " := by decide\n")
            summary.append((eid, "same" if same else "DIFFERENT"))
        else:
            summary.append((eid, "FR only"))

    # tables and formulas
    for eid, kind, base_name, payroll_name in [("rav", "bands", "rav", "rav"), ("tdl", "bands", "tdlAnnual", "tdlAnnual"),
                                                ("irpp-scale", "brackets", "tax69", "tax69"),
                                                ("note-irpp", "note", "noteMonthly5", "noteMonthly5")]:
        enc = encs[eid]
        tid = eid.replace("-", "_")
        var = "x" if kind == "brackets" else "s"
        out.append(f"/-! ### {eid}: {enc['cite']} -/\n")
        for lang, suf in LANGS.items():
            r = enc["readings"][lang]
            name = base_name + suf
            if kind == "bands":
                out.append(bands_def(name, r["bands"], doc(enc, r)))
            elif kind == "brackets":
                out.append(brackets_def(name, r["brackets"], doc(enc, r)))
            else:
                out.append(note_def(name, r["params"], doc(enc, r)))
        rf, re_ = enc["readings"]["fr"], enc["readings"]["en"]
        if kind == "bands":
            wit = witness(py_bands(rf["bands"]), py_bands(re_["bands"]), edges(rf["bands"] + re_["bands"]))
        else:
            key = "brackets" if kind == "brackets" else "params"
            wit = None if json.dumps(rf[key], sort_keys=True) == json.dumps(re_[key], sort_keys=True) else "?"
            if wit == "?":
                raise SystemExit(f"{eid}: readings differ; add a witness search for kind {kind}")
        out.append(fn_theorem(tid, base_name + "FR", base_name + "EN", var, wit))
        out.append(used_theorem(tid, payroll_name, base_name + "FR", var))
        summary.append((eid, "same" if wit is None else f"DIFFERENT at {wit}"))

    # composite: taxable income and take-home pay from the French parameters
    pf = params["fr"]
    a = whole(F(12 * 1000 * pf["expensesBp"], 10000), "expenses coefficient")
    c = whole(F(12 * 1000 * pf["cnpsBp"], 10000), "cnps coefficient")
    out.append("/-! ### Composite: the statute's taxable income and take-home pay, from the French readings -/\n")
    out.append("/-- Arts. 29, 34 and Décret 2016/072, from the encoded parameters (annual taxable income x 1 000). -/\n"
               f"def taxableStatuteFR (s : Int) : Int :=\n  12000 * s - min ({a} * s) {pf['expensesCapPerYear'] * 1000}"
               f" - {c} * min s {pf['cnpsCeiling']} - {pf['abatementPerYear'] * 1000}\n")
    out.append("theorem taxableStatute_used (s : Int) : taxableStatute s = taxableStatuteFR s := by\n"
               "  unfold taxableStatute taxableStatuteFR\n  omega\n")
    k_cnps = whole(F(12000000 * pf["cnpsBp"], 10000), "net cnps")
    k_tax = whole(10 + F(10 * pf["cacBp"], 10000), "net irpp+cac")
    k_cfc = whole(F(12000000 * pf["cfcBp"], 10000) * pf["cfcRound"], "net cfc")
    out.append("/-- Take-home pay x 12 000 000, from the encoded French readings. -/\n"
               f"def net12e7FR (s : Int) : Int :=\n  12000000 * s - {k_cnps} * min s {pf['cnpsCeiling']}"
               f" - {k_tax} * tax69FR (taxableStatuteFR s)\n    - {k_cfc} * (s / {pf['cfcRound']})"
               f" - 12000000 * ravFR s - 1000000 * tdlAnnualFR s\n")
    out.append("theorem net12e7_used (s : Int) : net12e7 s = net12e7FR s := by\n"
               "  unfold net12e7 net12e7FR\n  rw [rav_used, tdl_used, irpp_scale_used, taxableStatute_used]\n")
    out.append("end LeanLaw.Cm.Encoded\n")
    return "\n".join(out), summary


def main():
    text, summary = generate()
    if "--check" in sys.argv:
        current = open(OUT, encoding="utf-8", newline="").read() if OUT.exists() else ""
        if current != text:
            print(f"{OUT.relative_to(ROOT)} is out of date: run python -I tools/gen_lean.py")
            sys.exit(1)
        print(f"{OUT.relative_to(ROOT)} is up to date")
        return
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print(f"wrote {OUT.relative_to(ROOT)}")
    for eid, status in summary:
        print(f"  {eid:<16} French vs English: {status}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
