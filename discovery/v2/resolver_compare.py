"""Two third models on the same disputed items. The first version of the study (40 reports) used xAI Grok 4.7 as the
third model; this version uses Google Gemini 4 Neon for all 64. For every disputed item that both saw (same kind and same
claim text, or the same field), compare the decisions. -> v2/resolver_compare.json"""
import json, os, sys, pathlib
D = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(D)); sys.path.insert(0, os.environ.get("RESEARCHOS_ROOT", "."))
import resolve as R1
J = lambda p: json.load(open(D / p))
A2, B2, D2 = J("v2/A_verified.json")["reports"], J("v2/B_verified.json")["reports"], J("v2/disagreements.json")
A1, B1, D1 = J("v1_sample40/coding/A_verified.json")["reports"], J("v1_sample40/coding/B_verified.json")["reports"], J("v1_sample40/disagreements.json")
keep_same = keep_n = lev_same = lev_n = f_same = f_n = n = 0
for fn in sorted(os.listdir(D / "coding/resolved")):
    i = fn[:-5]
    if not (D / "v2/resolved" / fn).exists() or i not in D1 or i not in D2: continue
    n += 1; r1 = J(f"coding/resolved/{fn}")["resolution"]; r2 = J(f"v2/resolved/{fn}")["resolution"]
    it1 = {iid: (k, x) for iid, k, x, _ in R1.build(i, D1[i], A1[i], B1[i])[1]}
    it2 = {iid: (k, x) for iid, k, x, _ in R1.build(i, D2[i], A2[i], B2[i])[1]}
    t1 = {(it1[x["item_id"]][0], it1[x["item_id"]][1]["claim"]): x for x in r1["claims"] if x["item_id"] in it1}
    for x in r2["claims"]:
        if x["item_id"] not in it2: continue
        y = t1.get((it2[x["item_id"]][0], it2[x["item_id"]][1]["claim"]))
        if y is None: continue
        keep_n += 1; keep_same += bool(y.get("keep", True)) == bool(x["keep"])
        if y.get("keep", True) and x["keep"]: lev_n += 1; lev_same += y["ablation"] == x["ablation"]
    f1 = {x["field"]: x["value"] for x in r1["fields"] if x["field"] in D1[i]}
    for x in r2["fields"]:
        if x["field"] in f1 and x["field"] in D2[i]: f_n += 1; f_same += f1[x["field"]] == x["value"]
out = {"reports": n, "claim_keep": {"same": keep_same, "n": keep_n}, "claim_level": {"same": lev_same, "n": lev_n}, "fields": {"same": f_same, "n": f_n},
       "items": {"same": keep_same + f_same, "n": keep_n + f_n}}
json.dump(out, open(D / "v2/resolver_compare.json", "w"), indent=1); print(out)
