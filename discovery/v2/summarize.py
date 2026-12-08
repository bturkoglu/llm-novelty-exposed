"""All counts used in the paper, from v2/final_verified.json (64 reports) -> v2/numbers.json and v2/summary.md.
Also per-coder counts (A alone, B alone) and subsets (first 40, added 24, without the six Google reports)."""
import json, sys, collections, pathlib
D = pathlib.Path(__file__).resolve().parent.parent
S = json.load(open(D / "sample.json")); META = json.load(open(D / "arxiv_meta.json"))
FIRST = {i for v in S["strata"].values() for i in v["drawn"]}
STRATA = ["2020-2022", "2023", "2024", "2025", "2026"]
def stratum(i): y = 2000 + int(i[:2]); return "2020-2022" if y <= 2022 else str(y)
GOOGLE = {"electra", "big_bird", "gemma", "gemma2", "gemma3", "recurrent_gemma"}   # developer of the resolver model
# Reports on models for speech, music or images, by their titles: TrOCR (optical character recognition), GIT (image-to-text),
# MusicGen (music generation), KOSMOS-2.5 (multimodal literate model), Emu3 (multimodal generation), Moshi (speech-text), Aria (multimodal).
NONTEXT = {"trocr", "git", "musicgen", "kosmos2_5", "emu3", "moshi", "aria"}
NAMES = json.load(open(D / "v2/display_names.json"))
def frac(n, d): return {"n": n, "d": d, "pct": int(100 * n / d + 0.5) if d else None}     # halves round up

DESIGN = ("ARCH", "TRAIN")
def rule1(r):
    """Rule 1 (AMENDMENT-2; review round 3 of v13): True when the report has an own part (both coders) and every own part and
    every part of disputed origin has a controlled test; False when an own part has none; '?' when the outcome depends on a
    part of disputed origin; None when the report has neither an own part nor one of disputed origin."""
    at = [c for c in r["claims"] if c["category"] in DESIGN]
    nw = [c for c in at if c.get("origin") == "NEW"]; ds = [c for c in at if c.get("origin") in ("DISPUTED", "PENDING")]
    if any(c["ablation"] != "YES" for c in nw): return False
    if nw and all(c["ablation"] == "YES" for c in ds): return True
    return "?" if ds else None
def items(r):
    """The five measured rules (True = met). Rule 1: see rule1(). N2_all, the measure of the first version (every ARCH/TRAIN
    claim), is kept but not scored."""
    at = [c for c in r["claims"] if c["category"] in DESIGN]
    return {"N2_ablation": rule1(r), "N3_runs": r["seeds"] in ("MULTI", "VAR"),
            "N4_rerun": r["rerun"] == "YES", "N5_third": r["third_party"] == "YES",
            "N6_disclosure": r["data_disclosure"] == "FULL" and r["tokens_disclosed"] == "Y" and r["compute_disclosed"] == "Y",
            "N2_all": (all(c["ablation"] == "YES" for c in at) if at else None)}
SCORED = ("N2_ablation", "N3_runs", "N4_rerun", "N5_third", "N6_disclosure")
def met(r): it = items(r); return sum(1 for k in SCORED if it[k] is True)

def fig_c(R):
    """Fig. 5c: reports with an own part split by test (every = Rule 1 met; some = at least one own part tested; none),
    and the others by whether a part of disputed origin exists."""
    g = {"every": 0, "some": 0, "none": 0, "disputed_only": 0, "no_part": 0}
    for r in R:
        at = [c for c in r["claims"] if c["category"] in DESIGN]; nw = [c for c in at if c.get("origin") == "NEW"]
        if nw: g["every" if rule1(r) is True else ("some" if any(c["ablation"] == "YES" for c in nw) else "none")] += 1
        else: g["disputed_only" if any(c.get("origin") in ("DISPUTED", "PENDING") for c in at) else "no_part"] += 1
    return g

def oblock(R):
    """Origin of the design claims (AMENDMENT-2) and their evidence."""
    at = [c for r in R for c in r["claims"] if c["category"] in DESIGN]
    g = {k: [c for c in at if c.get("origin") == k] for k in ("NEW", "NOT_NEW")}
    dis = [c for c in at if c.get("origin") in ("DISPUTED", "PENDING")]
    ev = lambda L: {lev: frac(sum(c["ablation"] == v for c in L), len(L)) for lev, v in (("controlled", "YES"), ("confounded", "PARTIAL"), ("none", "NO"))}
    per = [[c["ablation"] for c in r["claims"] if c["category"] in DESIGN and c.get("origin") == "NEW"] for r in R]; wn = [x for x in per if x]
    return {"new": len(g["NEW"]), "not_new": len(g["NOT_NEW"]), "disputed": len(dis), "new_pct": frac(len(g["NEW"]), len(at)),
            "not_new_pct": frac(len(g["NOT_NEW"]), len(at)), "new_ev": ev(g["NEW"]), "not_new_ev": ev(g["NOT_NEW"]), "disputed_ev": ev(dis),
            "reports_with_new": len(wn), "reports_new_all": frac(sum(all(x == "YES" for x in p) for p in wn), len(wn)),
            "reports_new_any": frac(sum("YES" in p for p in wn), len(wn)), "reports_new_none": frac(sum("YES" not in p for p in wn), len(wn)),
            "reports_no_new": len(R) - len(wn), "reports_rule1_met": sum(1 for r in R if rule1(r) is True),
            "fig_c": fig_c(R),
            "reports_disputed_only": sum(1 for r in R if not any(c["category"] in DESIGN and c.get("origin") == "NEW" for c in r["claims"])
                                         and any(c["category"] in DESIGN and c.get("origin") in ("DISPUTED", "PENDING") for c in r["claims"]))}

def block(V, ids):
    R = [V[i] for i in ids]; n = len(R)
    at = [c for r in R for c in r["claims"] if c["category"] in ("ARCH", "TRAIN")]; k = len(at)
    ab = collections.Counter(c["ablation"] for c in at)
    per = [[c["ablation"] for c in r["claims"] if c["category"] in ("ARCH", "TRAIN")] for r in R]
    withc = [p for p in per if p]
    sc = collections.Counter(met(r) for r in R)
    return {"reports": n, "claims": k, "controlled": frac(ab["YES"], k), "confounded": frac(ab["PARTIAL"], k), "none": frac(ab["NO"], k),
            "by_category": {c: {"claims": sum(1 for x in at if x["category"] == c), "controlled": sum(1 for x in at if x["category"] == c and x["ablation"] == "YES")} for c in ("ARCH", "TRAIN")},
            "reports_no_claim": frac(n - len(withc), n), "reports_with_claim": len(withc),
            "reports_any_controlled": frac(sum("YES" in p for p in withc), len(withc)),
            "reports_all_controlled": frac(sum(all(x == "YES" for x in p) for p in withc), len(withc)),
            "reports_none_controlled": frac(sum("YES" not in p for p in withc), len(withc)),
            "multi_run": frac(sum(r["seeds"] in ("MULTI", "VAR") for r in R), n), "one_run": frac(sum(r["seeds"] == "ONE" for r in R), n), "rerun": frac(sum(r["rerun"] == "YES" for r in R), n),
            "rerun_some": frac(sum(r["rerun"] in ("YES", "MIXED") for r in R), n),
            "copied": frac(sum(r["scores_copied"] in ("YES", "MIXED") for r in R), n), "third_party": frac(sum(r["third_party"] == "YES" for r in R), n),
            "data_full": frac(sum(r["data_disclosure"] == "FULL" for r in R), n), "data_partial": frac(sum(r["data_disclosure"] == "PARTIAL" for r in R), n),
            "data_none": frac(sum(r["data_disclosure"] == "NONE" for r in R), n),
            "tokens": frac(sum(r["tokens_disclosed"] == "Y" for r in R), n), "compute": frac(sum(r["compute_disclosed"] == "Y" for r in R), n),
            "all_three": frac(sum(items(r)["N6_disclosure"] for r in R), n),
            "score_dist": {str(s): sc.get(s, 0) for s in range(6)}, "max_score": max(sc) if sc else 0,
            "origin": oblock(R) if ORI else None,
            "rule1_all": frac(sum(1 for r in R if items(r)["N2_all"]), len(withc))}

# ORIGIN codes (v2/origin.json): the final value for the final claims, each coder's own value for that coder's claims
ORI = json.load(open(D / "v2/origin.json")) if (D / "v2/origin.json").exists() else None
NEWL = ("OWN", "ADAPTED")
def tag_origin(V, who, Av=None, Bv=None):
    """Return a copy of V whose design claims carry 'origin' (NEW, NOT_NEW, DISPUTED or PENDING)."""
    import copy; sys.path.insert(0, str(D)); from agreement import align
    idx = {(i, it["claim"], it["page"]): it for i, L in ORI["reports"].items() for it in L}
    W = copy.deepcopy(V)
    for i, r in W.items():
        bmap = {}
        if who == "B":
            for x, y in align(Av[i]["claims"], Bv[i]["claims"])[0]: bmap[(y["claim"], y["page"])] = (x["claim"], x["page"])
        for c in r["claims"]:
            if c["category"] not in DESIGN: continue
            key = (i,) + (bmap.get((c["claim"], c["page"]), (c["claim"], c["page"])))
            it = idx[key]
            if who == "final": c["origin"] = it["final"]
            else:
                v = it[who]; c["origin"] = "PENDING" if v is None else ("NEW" if v in NEWL else "NOT_NEW")
    return W

if __name__ == "__main__":
    src = sys.argv[1] if len(sys.argv) > 1 else "final"
    F = json.load(open(D / f"v2/{src}_verified.json")); V = F["reports"]; ids = sorted(V)
    Bv = json.load(open(D / "v2/B_verified.json"))["reports"]; Av = json.load(open(D / "v2/A_verified.json"))["reports"]
    if ORI and src == "final": V = tag_origin(V, "final")
    out = {"source": src, "all": block(V, ids), "first40": block(V, [i for i in ids if i in FIRST]),
           "added24": block(V, [i for i in ids if i not in FIRST]),
           "no_google": block(V, [i for i in ids if V[i]["model"] not in GOOGLE]),
           "from2023": block(V, [i for i in ids if int(i[:2]) >= 23]),
           "text2023": block(V, [i for i in ids if int(i[:2]) >= 23 and V[i]["model"] not in NONTEXT]),
           "by_year": {s: block(V, [i for i in ids if stratum(i) == s]) for s in STRATA}}
    for c in ("A", "B"):
        p = D / f"v2/{c}_verified.json"
        if p.exists():
            X = json.load(open(p))["reports"]
            out[f"coder_{c}"] = block(tag_origin(X, c, Av, Bv) if ORI else X, ids)
    cat = collections.Counter(c["category"] for r in V.values() for c in r["claims"]); out["claim_categories"] = dict(cat.most_common())
    if src == "final":
        at = [c for r in V.values() for c in r["claims"] if c["category"] in ("ARCH", "TRAIN")]
        out["claim_source"] = dict(collections.Counter("agreed" if c["source"] == "agreed" else "resolved" for c in at))
        out["controlled_source"] = dict(collections.Counter("agreed" if c["source"] == "agreed" else "resolved" for c in at if c["ablation"] == "YES"))
        out["resolver_stats"] = F.get("stats")
        out["pending"] = {"n": len(F.get("pending") or []), "ids": F.get("pending") or []}
    ren = {(Av[i]["model"], x["new_name"].strip().lower()) for i in ids for V_ in (Av, Bv) for x in V_[i]["renames"]}
    out["renames"] = {"cases": len(ren), "reports": len({m for m, _ in ren}), "list": sorted(f"{NAMES[m]}: {n}" for m, n in ren)}
    # how the claims about architecture or training came about: listed by each coder, matched, settled
    sys.path.insert(0, str(D)); from agreement import align, jac
    la = lb = mp = ms = ao = bo = 0
    for i in ids:
        pr, oa, ob = align(Av[i]["claims"], Bv[i]["claims"]); mp += len(pr); ms += sum(x["ablation"] == y["ablation"] for x, y in pr)
        ao += len(oa); bo += len(ob); la += len(pr) + len(oa); lb += len(pr) + len(ob)
    out["flow"] = {"A_listed": la, "B_listed": lb, "distinct": mp + ao + bo, "matched": mp, "matched_same_level": ms, "matched_differ": mp - ms, "A_only": ao, "B_only": bo, "single": ao + bo}
    if src == "final":
        st = F.get("stats") or {}; kept = sum(1 for r in V.values() for c in r["claims"] if c.get("source", "").startswith("resolved:") and not c["source"].endswith("pair"))
        out["flow"].update({"single_kept": kept, "single_dropped": st.get("claims_not_kept", 0), "single_pending": st.get("claims_pending_single", 0)})
        dup = sum(1 for r in V.values() for a_ in range(len(r["claims"])) for b_ in range(a_ + 1, len(r["claims"]))
                  if all(r["claims"][k]["category"] in ("ARCH", "TRAIN") for k in (a_, b_)) and jac(r["claims"][a_]["claim"], r["claims"][b_]["claim"]) >= 0.5)
        out["flow"]["near_duplicates"] = dup
    if src == "final":      # only the claims that both coders listed (no keep or drop decision of the third model)
        import copy as _cp; W = _cp.deepcopy(V)
        for r in W.values(): r["claims"] = [c for c in r["claims"] if c["category"] not in DESIGN or c.get("source") == "agreed" or c.get("source", "").endswith("pair")]
        out["both_listed"] = block(W, ids)
    out["subset_none"] = {c: {"first": block(X, [i for i in ids if i in FIRST])["none"]["pct"], "other": block(X, [i for i in ids if i not in FIRST])["none"]["pct"]}
                          for c, X in (("A", Av), ("B", Bv))}
    out["nontext"] = {"n": sum(1 for i in ids if V[i]["model"] in NONTEXT), "from2023": sum(1 for i in ids if V[i]["model"] in NONTEXT and int(i[:2]) >= 23)}
    out["quote_check"] = {c: json.load(open(D / f"v2/{c}_verified.json"))["stats"] for c in ("A", "B")}
    catA = collections.Counter(c["category"] for i in ids for c in Av[i]["claims"])
    out["coder_A_all_claims"] = {"total": sum(catA.values()), "arch_train": catA["ARCH"] + catA["TRAIN"], "other": sum(catA.values()) - catA["ARCH"] - catA["TRAIN"], "by_category": dict(catA.most_common())}
    # code reuse of the architecture behind each report (core blocks taken from another model) against its claims
    TL = {r["model"]: r for r in json.load(open(D / "timeline.json"))}
    def xt(sel):
        rr = [V[i] for i in ids if sel(TL[V[i]["model"]]["n_core_borrowed"])]
        ar = [[c["ablation"] for c in r["claims"] if c["category"] == "ARCH"] for r in rr]; fl = [x for a_ in ar for x in a_]
        return {"reports": len(rr), "with_arch_claim": sum(1 for a_ in ar if a_), "arch_claims": len(fl), "controlled": fl.count("YES"), "confounded": fl.count("PARTIAL"), "none": fl.count("NO"),
                "controlled_pct": int(100 * fl.count("YES") / len(fl) + 0.5) if fl else None}
    out["reuse_x_claims"] = {"reuse2": xt(lambda k: k >= 2), "own": xt(lambda k: k < 2)}
    def xo(sel):      # reports whose architecture takes >= 2 core blocks vs the others: an own part of the architecture (both coders)
        rr = [V[i] for i in ids if sel(TL[V[i]["model"]]["n_core_borrowed"])]
        own = sum(1 for r in rr if any(c["category"] == "ARCH" and c.get("origin") == "NEW" for c in r["claims"]))
        dis = sum(1 for r in rr if not any(c["category"] == "ARCH" and c.get("origin") == "NEW" for c in r["claims"])
                  and any(c["category"] == "ARCH" and c.get("origin") in ("DISPUTED", "PENDING") for c in r["claims"]))
        return {"reports": len(rr), "own_arch": own, "disputed_arch_only": dis, "pct": int(100 * own / len(rr) + 0.5) if rr else None,
                "from2024": sum(1 for i in ids if sel(TL[V[i]["model"]]["n_core_borrowed"]) and int(i[:2]) >= 24)}
    out["reuse_x_origin"] = {"reuse2": xo(lambda k: k >= 2), "other": xo(lambda k: k < 2)}
    rows = []
    for i in ids:
        r = V[i]; it = items(r); at = [c["ablation"] for c in r["claims"] if c["category"] in ("ARCH", "TRAIN")]
        rows.append({"arxiv": i, "model": r["model"], "name": NAMES[r["model"]], "year": 2000 + int(i[:2]), "stratum": stratum(i), "first40": i in FIRST,
                     "claims": len(at), "controlled": at.count("YES"), "confounded": at.count("PARTIAL"), "none": at.count("NO"),
                     "seeds": r["seeds"], "rerun": r["rerun"], "scores_copied": r["scores_copied"], "third_party": r["third_party"],
                     "data": r["data_disclosure"], "tokens": r["tokens_disclosed"], "compute": r["compute_disclosed"],
                     "items": it, "met": met(r), "renames": len(r.get("renames") or []),
                     "new": sum(1 for c in r["claims"] if c["category"] in DESIGN and c.get("origin") == "NEW"),
                     "new_controlled": sum(1 for c in r["claims"] if c["category"] in DESIGN and c.get("origin") == "NEW" and c["ablation"] == "YES"),
                     "disputed": sum(1 for c in r["claims"] if c["category"] in DESIGN and c.get("origin") in ("DISPUTED", "PENDING"))})
    out["rows"] = rows; out["top"] = [x["name"] for x in rows if x["met"] == out["all"]["max_score"]]
    out["top_list"] = out["top"][0] if len(out["top"]) == 1 else ", ".join(out["top"][:-1]) + " and " + out["top"][-1]
    out["top_n"] = len(out["top"])
    full = [x["name"] for x in rows if x["items"]["N2_ablation"] is True]
    out["all_tested_list"] = (full[0] if len(full) == 1 else ", ".join(full[:-1]) + " and " + full[-1]) if full else ""; out["all_tested_n"] = len(full)
    if ORI:
        out["origin_coding"] = {"items": sum(len(L) for L in ORI["reports"].values()), "reports": len(ORI["reports"]),
                                "kappa4": ORI["agreement"]["four_levels"]["kappa"], "agree4": int(100 * (ORI["agreement"]["four_levels"]["agree"] or 0) + 0.5),
                                "n4": ORI["agreement"]["four_levels"]["n"], "kappa2": ORI["agreement"]["called_new"]["kappa"], "agree2": int(100 * (ORI["agreement"]["called_new"]["agree"] or 0) + 0.5),
                                "quote_check": ORI["quote_check"], "provisional": ORI.get("provisional", False), "pending": len(ORI.get("pending") or [])}
        # both coders' four-level codes on the final design claims that are NOT_NEW: credited to earlier work or no origin stated
        idx = {(i, it["claim"], it["page"]): it for i, L in ORI["reports"].items() for it in L}
        nn = [idx[(i, c["claim"], c["page"])] for i in ids for c in V[i]["claims"] if c["category"] in DESIGN and c.get("origin") == "NOT_NEW"]
        out["origin_coding"]["not_new_both_adopted"] = sum(1 for it in nn if it["A"] == it["B"] == "ADOPTED")
        out["origin_coding"]["not_new_both_unstated"] = sum(1 for it in nn if it["A"] == it["B"] == "UNSTATED")
    # v13 review: uncertainty, disputed-origin bounds, training runs of the reports with a controlled test, subset test
    import random
    def share(R, org):
        L = [c["ablation"] for r in R for c in r["claims"] if c["category"] in DESIGN and c.get("origin") in org]
        return L.count("YES"), len(L)
    def boot(org, n=10000):      # 95% percentile interval, resampling reports (claims of one report stay together)
        rng = random.Random(1); R = [V[i] for i in ids]; xs = []
        for _ in range(n):
            k, d = share([R[rng.randrange(len(R))] for _ in R], org)
            if d: xs.append(100 * k / d)
        xs.sort(); return {"lo": int(xs[int(0.025 * len(xs))] + 0.5), "hi": int(xs[int(0.975 * len(xs)) - 1] + 0.5)}
    if ORI and src == "final":
        R_ = [V[i] for i in ids]; kn, dn = share(R_, ("NEW",)); kd, dd = share(R_, ("DISPUTED", "PENDING")); ko, do = share(R_, ("NOT_NEW",))
        ctl = [r for r in R_ if any(c["category"] in DESIGN and c["ablation"] == "YES" for c in r["claims"])]
        mr = [r for r in R_ if r["seeds"] in ("MULTI", "VAR")]
        out["evidence_stats"] = {
            "new_ci": boot(("NEW",)), "not_new_ci": boot(("NOT_NEW",)),
            "new_if_disputed_own": frac(kn + kd, dn + dd), "not_new_if_disputed_not_own": frac(ko + kd, do + dd),
            "controlled_reports": len(ctl), "controlled_reports_multi": sum(r["seeds"] in ("MULTI", "VAR") for r in ctl),
            "multi_reports": len(mr), "multi_reports_with_controlled": sum(r in ctl for r in mr),
            "new_min": frac(kn, dn + dd - kd), "new_max": frac(kn + kd, dn + kd)}
        import re as _re
        at_all = [c for r in R_ for c in r["claims"] if c["category"] in DESIGN]
        cv = [c for c in at_all if c["ablation"] == "PARTIAL" and _re.search(r"curve|figure|fig\.|plot", c.get("ablation_quote") or "", _re.I)]
        out["curves"] = {"n": len(cv), "d": sum(c["ablation"] == "PARTIAL" for c in at_all),
                         "pct_if": int(100 * (sum(c["ablation"] == "YES" for c in at_all) + len(cv)) / len(at_all) + 0.5)}
        nw_ = [c for c in at_all if c.get("origin") == "NEW"]; cvn = [c for c in cv if c.get("origin") == "NEW"]
        out["curves"].update({"own_n": len(cvn), "own_d": sum(c["ablation"] == "PARTIAL" for c in nw_),
                              "own_pct_if": int(100 * (sum(c["ablation"] == "YES" for c in nw_) + len(cvn)) / len(nw_) + 0.5) if nw_ else None})
    def none_diff(first):
        a_ = block(V, [i for i in ids if i in first])["none"]; b_ = block(V, [i for i in ids if i not in first])["none"]
        return 100 * a_["n"] / a_["d"] - 100 * b_["n"] / b_["d"]
    # the first 40 were drawn at random within year strata, so the labels are permuted within strata
    by_s = collections.defaultdict(list)
    for i in ids: by_s[stratum(i)].append(i)
    k_s = {s: sum(i in FIRST for i in L) for s, L in by_s.items()}
    obs = none_diff(FIRST); rng = random.Random(1); hits = 0; NP = 5000
    for _ in range(NP):
        perm = {i for s, L in by_s.items() for i in rng.sample(L, k_s[s])}; hits += abs(none_diff(perm)) >= abs(obs) - 1e-9
    out["subset_test"] = {"diff": round(obs, 1), "p": round((hits + 1) / (NP + 1), 3), "permutations": NP, "within_strata": k_s}
    # the same permutations for the other columns of Table V (controlled, own, >1 run, rerun, disclosure)
    def cols(first):
        a_, b_ = block(V, [i for i in ids if i in first]), block(V, [i for i in ids if i not in first])
        g = lambda x: 100 * x["n"] / x["d"] if x["d"] else 0.0
        own = lambda b: b["origin"]["new_ev"]["controlled"] if b.get("origin") else {"n": 0, "d": 0}
        return {"controlled": g(a_["controlled"]) - g(b_["controlled"]), "own": g(own(a_)) - g(own(b_)), "multi_run": g(a_["multi_run"]) - g(b_["multi_run"]),
                "rerun": g(a_["rerun"]) - g(b_["rerun"]), "all_three": g(a_["all_three"]) - g(b_["all_three"])}
    o2 = cols(FIRST); rng = random.Random(2); h2 = {k: 0 for k in o2}; NP2 = 2000
    for _ in range(NP2):
        perm = {i for s, L in by_s.items() for i in rng.sample(L, k_s[s])}; d2 = cols(perm)
        for k_ in o2: h2[k_] += abs(d2[k_]) >= abs(o2[k_]) - 1e-9
    out["subset_test"]["others"] = {k_: {"diff": round(o2[k_], 1), "p": round((h2[k_] + 1) / (NP2 + 1), 3)} for k_ in o2}
    out["subset_test"]["others_min"] = min(v["p"] for v in out["subset_test"]["others"].values())
    KJ = D / "v2/kind.json"
    if KJ.exists():
        K = json.load(open(KJ)); fc = K["counts"]["final"]; n = K["n"]; six = ("DESIGN", "DATA_SCALE", "EFFICIENCY", "EVALUATION", "RESULT", "ACCESS")
        agreed = n - fc.get("DISPUTED", 0) - fc.get("PENDING", 0)
        out["kind"] = {"n": n, "pct": {k: int(100 * fc.get(k, 0) / n + 0.5) for k in six + ("OTHER", "DISPUTED", "PENDING")},
                       "count": {k: fc.get(k, 0) for k in six + ("OTHER", "DISPUTED", "PENDING")},
                       "kappa": K["agreement"]["kappa"], "agree": int(100 * (K["agreement"]["agree"] or 0) + 0.5),
                       "six_of_agreed": int(100 * sum(fc.get(k, 0) for k in six) / agreed + 0.5) if agreed else None,
                       "listed_A": sum(1 for x in K["items"] if x["lister"] == "A"), "listed_B": sum(1 for x in K["items"] if x["lister"] == "B"),
                       "provisional": K.get("provisional", False)}
        byl = {c: [x["final"] for x in K["items"] if x["lister"] == c] for c in "AB"}
        out["kind"]["by_lister"] = {c: {k: int(100 * L.count(k) / len(L) + 0.5) for k in six} for c, L in byl.items() if L}
        if len(out["kind"]["by_lister"]) == 2: out["kind"]["lister_maxdiff"] = max(abs(out["kind"]["by_lister"]["A"][k] - out["kind"]["by_lister"]["B"][k]) for k in six)
        if len(out["kind"]["by_lister"]) == 2:      # each list against the pooled shares of Fig. 5a (pooled counts a claim both listed twice)
            out["kind"]["lister_maxdiff_pooled"] = max(abs(out["kind"]["by_lister"][c][k] - out["kind"]["pct"][k]) for c in "AB" for k in six)
        at_ = [x for x in K["items"] if x["category"] in DESIGN and x["final"] not in ("DISPUTED", "PENDING")]
        out["kind"]["archtrain_design"] = frac(sum(x["final"] == "DESIGN" for x in at_), len(at_))
    json.dump(out, open(D / f"v2/numbers{'' if src == 'final' else '_' + src}.json", "w"), indent=1, ensure_ascii=False)
    a = out["all"]; f = lambda x: f"{x['n']}/{x['d']} ({x['pct']}%)"
    L = [f"# Coding summary, {src}, 64 reports (quote check v2)\n", "| set | reports | claims | controlled | confounded | none | >1 run | rerun | copied | 3rd party | data full | tokens | compute | all three |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for name, b in [("all", a), ("first 40", out["first40"]), ("added 24", out["added24"]), ("without Google", out["no_google"])] + [(s, out["by_year"][s]) for s in STRATA] + [(k, out[k]) for k in ("coder_A", "coder_B") if k in out]:
        L.append(f"| {name} | {b['reports']} | {b['claims']} | {f(b['controlled'])} | {f(b['confounded'])} | {f(b['none'])} | {f(b['multi_run'])} | {f(b['rerun'])} | {f(b['copied'])} | {f(b['third_party'])} | {f(b['data_full'])} | {f(b['tokens'])} | {f(b['compute'])} | {f(b['all_three'])} |")
    L.append(f"\nReports: no ARCH/TRAIN claim {f(a['reports_no_claim'])}; with claims {a['reports_with_claim']}: any controlled {f(a['reports_any_controlled'])}, all controlled {f(a['reports_all_controlled'])}.")
    L.append(f"Scores (items met): {a['score_dist']}; top: {out['top']}"); L.append(f"Claim categories: {out['claim_categories']}")
    if src == "final": L.append(f"Claim source: {out['claim_source']}; controlled: {out['controlled_source']}; resolver: {out['resolver_stats']}")
    open(D / f"v2/summary{'' if src == 'final' else '_' + src}.md", "w").write("\n".join(L)); print("\n".join(L))
