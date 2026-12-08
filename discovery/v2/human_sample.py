"""Sheet for a human check of the model coding. Draws, with a fixed seed, 30 final claims about architecture or training
(10 per evidence level where available) and 20 report-level values, and adds every proposed renaming case.
The author reads the quoted page and fills in the two empty columns. Output: v2/human_check.csv
Refuses to run while the third pass is incomplete, because the set of final claims would still change (use --draft to test)."""
import csv, json, random, sys, pathlib
D = pathlib.Path(__file__).resolve().parent.parent
F = json.load(open(D / "v2/final_verified.json")); V = F["reports"]; NAMES = json.load(open(D / "v2/display_names.json"))
if F.get("pending") and "--draft" not in sys.argv: sys.exit(f"third pass incomplete: {len(F['pending'])} reports pending")
A = json.load(open(D / "v2/A_verified.json"))["reports"]; B = json.load(open(D / "v2/B_verified.json"))["reports"]
rnd = random.Random(20261204); rows = []
LEV = {"YES": "controlled", "PARTIAL": "confounded", "NO": "none"}
cl = [(i, c) for i in sorted(V) for c in V[i]["claims"] if c["category"] in ("ARCH", "TRAIN")]
for lev in ("YES", "PARTIAL", "NO"):
    pool = [x for x in cl if x[1]["ablation"] == lev]
    for i, c in rnd.sample(pool, min(10, len(pool))):
        rows.append(["claim", NAMES[V[i]["model"]], i, c.get("page", ""), c["claim"], c.get("quote", ""), "evidence level", LEV[lev],
                     c.get("ablation_page", ""), c.get("ablation_quote", ""), "", ""])
FIELDS = ["seeds", "rerun", "scores_copied", "third_party", "data_disclosure", "tokens_disclosed", "compute_disclosed"]
for i, f in rnd.sample([(i, f) for i in sorted(V) for f in FIELDS], 20):
    ev = A[i].get(f + "_evidence") or {}
    rows.append(["value", NAMES[V[i]["model"]], i, "", "", "", f, V[i][f], ev.get("page", ""), ev.get("quote", ""), "", ""])
seen = set()
for i in sorted(V):
    for src in (A, B):
        for r in src[i]["renames"]:
            k = (i, r["new_name"].strip().lower())
            if k in seen: continue
            seen.add(k); rows.append(["renaming", NAMES[V[i]["model"]], i, r["page"], f"{r['new_name']} <- {r['existing_technique']}", r["quote"],
                                      "origin stated in the passage?", "yes (as reported in the paper)", r["page"], r["quote"], "", ""])
# v13 (AMENDMENT-2/2b): the origin of 15 final claims (5 per group where available) and the kind of 15 listed claims.
# A separate generator keeps the rows above unchanged.
r2 = random.Random(20261208)
OJ = D / "v2/origin.json"; KJ = D / "v2/kind.json"
if OJ.exists() and KJ.exists():
    oidx = {(i, it["claim"], it["page"]): it for i, L in json.load(open(OJ))["reports"].items() for it in L}
    tagged = [(i, c, oidx[(i, c["claim"], c["page"])]) for i, c in cl]
    for g in ("NEW", "NOT_NEW", "DISPUTED"):
        pool = [x for x in tagged if x[2]["final"] == g]
        for i, c, it in r2.sample(pool, min(5, len(pool))):
            rows.append(["origin", NAMES[V[i]["model"]], i, c.get("page", ""), c["claim"], c.get("quote", ""), "origin of the part",
                         f"{g} (first coder {it['A']}, second coder {it['B']})", it.get("A_page", ""),
                         f"first coder: {it.get('A_quote', '')} | second coder (p. {it.get('B_page', '')}): {it.get('B_quote', '')}", "", ""])
    for k in r2.sample(json.load(open(KJ))["items"], 15):
        rows.append(["kind", NAMES[V[k["arxiv"]]["model"]], k["arxiv"], "", k["claim"], "", "kind of claim",
                     f"{k['final']} (first coder {k['A']}, second coder {k['B']})", "", "", "", ""])
with open(D / "v2/human_check.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["kind", "report", "arxiv", "claim_page", "claim_or_case", "claim_quote", "item", "coded_value", "evidence_page", "evidence_quote",
                                    "AUTHOR_VALUE", "AUTHOR_NOTE"]); w.writerows(rows)
print(len(rows), "rows ->", D / "v2/human_check.csv", "(DRAFT: coding not final)" if F.get("pending") else "")
