"""Quote check, version 2 (AMENDMENT-1, 2026-12-04). Same rule as verify_quotes.py: a coded value survives only if its
quote is found verbatim (after whitespace/hyphenation/case normalisation) on the stated page or an adjacent one.
Change: the quote is searched in two extractions of the same PDF page, the layout text the coders read
(`pdftotext -layout`) and the reading-order text (`pdftotext`). In two-column reports the layout text interleaves the
columns, so a sentence that a coder quoted correctly was often not contiguous there and the value was wrongly lowered.
A quote absent from the PDF still fails. Usage: quotes.py A|B -> v2/<coder>_verified.json"""
import json, re, sys, subprocess, pathlib
D = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(D))
from verify_quotes import norm, FIELDS, LOW
from code_reports import pages

def raw_pages(arxiv):
    f = D / "_cache/reports" / f"{arxiv}.raw.txt"
    if not f.exists():
        subprocess.run(["pdftotext", str(D / "_cache/reports" / f"{arxiv}.pdf"), str(f)], check=True)
    return f.read_text(errors="replace").split("\f")

def page_sets(arxiv):
    L = [norm(p) for p in pages(arxiv)]; R = [norm(p) for p in raw_pages(arxiv)]
    return L, R

def found(q, pg, PS):
    nq = norm(q)
    if len(nq) < 20: return False
    for P in PS:
        for p in (pg, pg - 1, pg + 1):
            if 1 <= p <= len(P) and nq in P[p - 1]: return True
    return False

def verify(coder):
    out, stats = {}, {"checked": 0, "failed": 0, "found_only_in_reading_order": 0}
    for f in sorted((D / "coding" / coder).glob("*.json")):
        d = json.load(open(f)); c = d["coding"]; PS = page_sets(d["arxiv"])
        v = {"is_release_report": c["is_release_report"], "comparators": c["comparators"], "failed": []}
        def chk(label, q, pg):
            stats["checked"] += 1
            ok = found(q, pg, PS)
            if ok and not found(q, pg, PS[:1]): stats["found_only_in_reading_order"] += 1
            if not ok: stats["failed"] += 1; v["failed"].append({"field": label, "quote": q[:120], "page": pg})
            return ok
        v["claims"] = []
        for i, k in enumerate(c["claims"]):
            if not chk(f"claim{i}", k["quote"], k["page"]): continue
            ab = k["ablation"]
            if ab in ("YES", "PARTIAL") and not chk(f"claim{i}.ablation", k["ablation_quote"], k["ablation_page"]): ab = "NO"
            v["claims"].append({"category": k["category"], "ablation": ab, "claim": k["claim"], "page": k["page"],
                               "quote": k["quote"], "ablation_quote": k["ablation_quote"] if ab != "NO" or k["ablation"] == "NO" else "",
                               "ablation_page": k["ablation_page"]})
        for fld in FIELDS:
            val = c[fld]["value"]
            if val != LOW[fld] and not chk(fld, c[fld]["quote"], c[fld]["page"]): val = LOW[fld]
            v[fld] = val
            v[fld + "_evidence"] = {"quote": c[fld]["quote"], "page": c[fld]["page"]} if val == c[fld]["value"] else {"quote": "", "page": 0}
        v["renames"] = [r for i, r in enumerate(c["renames"]) if chk(f"rename{i}", r["quote"], r["page"])]
        out[d["arxiv"]] = {"model": d["model"], **v}
    json.dump({"coder": coder, "quote_check": "v2 (layout or reading-order text)", "stats": stats, "reports": out},
              open(D / "v2" / f"{coder}_verified.json", "w"), indent=1)
    print(coder, len(out), "reports;", stats)

if __name__ == "__main__":
    verify(sys.argv[1])
