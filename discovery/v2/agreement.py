"""Inter-coder agreement on all 64 reports with quote check v2. Same definitions as ../agreement.py.
Output: v2/agreement.json (all, first 40, added 24), v2/disagreements.json (input to the resolution pass)."""
import json, sys, collections, pathlib
D = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(D))
from agreement import FIELDS, kappa, align
S = json.load(open(D / "sample.json"))
FIRST = {i for v in S["strata"].values() for i in v["drawn"]}

def run(A, B, ids):
    res, dis = {}, collections.defaultdict(dict)
    for f in FIELDS:
        k, n, po = kappa([(A[i][f], B[i][f]) for i in ids]); res[f] = {"kappa": k, "n": n, "agree": po}
        for i in ids:
            if A[i][f] != B[i][f]: dis[i][f] = {"A": A[i][f], "B": B[i][f]}
    abl, ua, ub = [], 0, 0
    for i in ids:
        pairs, oa, ob = align(A[i]["claims"], B[i]["claims"]); ua += len(oa); ub += len(ob)
        for x, y in pairs:
            abl.append((x["ablation"], y["ablation"]))
            if x["ablation"] != y["ablation"]: dis[i].setdefault("ablation", []).append({"A": x, "B": y})
        if oa or ob: dis[i]["unaligned_arch_train"] = {"A_only": oa, "B_only": ob}
    k, n, po = kappa(abl); res["C2_ablation_aligned"] = {"kappa": k, "n": n, "agree": po, "A_only": ua, "B_only": ub}
    return res, dis

if __name__ == "__main__":
    A = json.load(open(D / "v2/A_verified.json"))["reports"]; B = json.load(open(D / "v2/B_verified.json"))["reports"]
    ids = sorted(set(A) & set(B)); out = {}
    res, dis = run(A, B, ids); out["all"] = res
    out["first40"], _ = run(A, B, [i for i in ids if i in FIRST]); out["added24"], _ = run(A, B, [i for i in ids if i not in FIRST])
    json.dump(out, open(D / "v2/agreement.json", "w"), indent=1); json.dump(dis, open(D / "v2/disagreements.json", "w"), indent=1)
    for name, r in out.items():
        print(name); [print(f"  {f:22} kappa {v['kappa']}  agree {v['agree']}  n {v['n']}" + (f"  A-only {v['A_only']} B-only {v['B_only']}" if 'A_only' in v else "")) for f, v in r.items()]
    print("reports with any disagreement:", len(dis), "/", len(ids))
