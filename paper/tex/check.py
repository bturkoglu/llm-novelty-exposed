"""Deterministic checks of the built paper. Exit 1 on any failure.
1 build: no unresolved marker, citation or reference; every one of the 64 reports is cited.
2 prose: each qualitative statement in sections/*.md that depends on the data is asserted against the data files.
3 style: words and marks the author does not want."""
import glob, json, re, sys, pathlib
T = pathlib.Path(__file__).resolve().parent; D = T.parent.parent / "discovery"
N = json.load(open(D / "v2/numbers.json")); AG = json.load(open(D / "v2/agreement.json"))["all"]; VE = json.load(open(D / "v2/venues.json"))
RU = json.load(open(T / "gen/reuse.json")); body = open(T / "body.tex").read(); log = open(T / "main.log", errors="ignore").read()
md = "\n".join(open(f).read() for f in sorted(glob.glob(str(T.parent / "sections/*.md"))))
fails = []
def ok(name, cond):
    if not cond: fails.append(name)
    print(("ok   " if cond else "FAIL ") + name)
# 1 build
ok("no unresolved marker in body.tex", not re.search(r"\[@|\{\{|@@|\{[FTS]:", body))
ok("no undefined citation or reference", "undefined on input line" not in log and "There were undefined" not in log)
ok("no multiply defined label", "multiply defined" not in log)
RK = json.load(open(T / "gen/report_keys.json")); cited = set()
for f in ["body.tex"] + glob.glob(str(T / "tables/*.tex")) + glob.glob(str(T / "figs/*.tex")):
    for m in re.finditer(r"\\cite\{([^}]*)\}", open(T / f if not str(f).startswith("/") else f).read()): cited |= {x.strip() for x in m.group(1).split(",")}
ok(f"all {len(RK)} coded reports are cited", all(k in cited for k in RK.values()))
bib = open(T / "refs.bib").read(); ok("every cited key has a bib entry", all(("{" + k + ",") in bib for k in cited))
# 2 prose
a = N["all"]; R = {r["model"]: r for r in N["rows"]}; O = a["origin"]; K = N["kind"]; OC = N["origin_coding"]
ok("coding is final (no report pending)", N.get("pending", {}).get("n", 0) == 0)
ok("origin coding is complete (both coders, no PENDING claim)", not OC["provisional"] and OC["pending"] == 0)
ok("kind coding is complete (both coders)", not K["provisional"] and K["count"]["PENDING"] == 0)
six = ["DESIGN", "RESULT", "DATA_SCALE", "ACCESS", "EFFICIENCY", "EVALUATION"]
ok("'a design is the most common kind, followed by results and data or scale'", K["count"]["DESIGN"] > K["count"]["RESULT"] > K["count"]["DATA_SCALE"] > max(K["count"][k] for k in six[3:]))
ok("'the coders listed <A> and <B> claims' matches the claim lists", K["listed_A"] == N["coder_A_all_claims"]["total"] and K["listed_A"] + K["listed_B"] == K["n"])
ok("origin groups add up to the claims about architecture or training", O["new"] + O["not_new"] + O["disputed"] == a["claims"])
ok("'Mistral 7B ... cites the papers that introduced them' (both claims NOT_NEW, both coders ADOPTED)",
   R["mistral"]["new"] == 0 and R["mistral"]["claims"] == 2)
ok("'fewer than half of the claims about own parts come with a controlled test'", O["new_ev"]["controlled"]["pct"] < 50)
_ORI = [c for v in json.load(open(D / "v2/origin.json"))["reports"].values() for c in v]
ok("'For <not_new>, both found that the report does not present the part as its own' (NOT_NEW = both coders ADOPTED or UNSTATED)",
   all(c["A"] in ("ADOPTED", "UNSTATED") and c["B"] in ("ADOPTED", "UNSTATED") for c in _ORI if c["final"] == "NOT_NEW"))
ok("'however the claims of disputed origin are assigned, the share stays between <min> and <max>%' brackets the agreed share",
   (N.get("evidence_stats") or {}).get("new_min", {}).get("pct", 101) <= O["new_ev"]["controlled"]["pct"] <= (N.get("evidence_stats") or {}).get("new_max", {}).get("pct", -1))
ok("'<names> meet <max>' is plural", N["top_n"] >= 2)
rows = [N[k] for k in ("all", "first40", "added24", "text2023", "no_google", "both_listed", "coder_A", "coder_B")]
ok("'in every row fewer than half of the claims come with a controlled test'", all(b["controlled"]["pct"] < 50 for b in rows))
ok("'... including the claims about the report's own parts' (Own column below 50% in every row)", all(b["origin"]["new_ev"]["controlled"]["pct"] < 50 for b in rows))
ok("'in every row few reports give all three'", all(b["all_three"]["pct"] <= 20 for b in rows))
lowest = min(AG, key=lambda k: AG[k]["kappa"])
ok("'agreement was lowest for the data mixture' (report-level items)", lowest == "data_disclosure")
ok("'no report meets more than <max>' and max < 5", a["max_score"] < 5)
ok("'no other model lends more than' (lenders sorted)", RU["lenders"][0][1] > RU["lenders"][1][1])
it = lambda m: tuple(R[m]["items"][k] for k in ("N2_ablation", "N3_runs", "N4_rerun", "N5_third", "N6_disclosure"))
ok("worked example Mistral 7B matches the table (none,no,yes,yes,no)", it("mistral") == (None, False, True, True, False))
ok("worked example Mamba matches the table (yes,no,no,no,no)", it("mamba") == (True, False, False, False, False))
ok("'Mamba ... presents two design parts as its own ... and tests both'", R["mamba"]["new"] == 2 and R["mamba"]["new_controlled"] == 2)
ok("Mamba table cells: runs ONE, rerun n.r., third party no, data full, tokens yes, compute no",
   (R["mamba"]["seeds"], R["mamba"]["rerun"], R["mamba"]["third_party"], R["mamba"]["data"], R["mamba"]["tokens"], R["mamba"]["compute"]) == ("ONE", "NR", "NO", "FULL", "Y", "N"))
ok("'only Mamba says that a result comes from a single run'", [r["model"] for r in N["rows"] if r["seeds"] == "ONE"] == ["mamba"])
ES = N.get("evidence_stats") or {}
ctl_multi = sorted(r["model"] for r in N["rows"] if r["controlled"] > 0 and r["seeds"] in ("MULTI", "VAR"))
ok("'only two of the reports that give a controlled test also state more than one training run, ELECTRA and X-MOD' (their runs are fine-tuning runs: ELECTRA p. 4 'median of 10 fine-tuning runs from the same pre-trained checkpoint', X-MOD p. 5 fine-tuning setup, checked by hand 2026-12-08)",
   ctl_multi == ["electra", "xmod"] and ES.get("controlled_reports_multi") == 2)
ok("'gives p = ... and at least ... for the other columns' (all p of 0.05 or more)", N["subset_test"]["p"] >= 0.05 and N["subset_test"]["others_min"] >= 0.05)
ok("'the split between a confounded test and no test is thus less certain than the share of controlled tests' (controlled differs less and its p is larger)",
   abs(N["subset_test"]["others"]["controlled"]["diff"]) < abs(N["subset_test"]["diff"]) and N["subset_test"]["others"]["controlled"]["p"] > N["subset_test"]["p"])
ok("'In <n> of the <d> confounded claims the quote points to a figure or a curve' (at least one)", N["curves"]["n"] >= 1 and N["curves"]["pct_if"] > a["controlled"]["pct"])
ok("'older architectures later rewritten as modular files ... among them <k> of the <n> from 2020 to 2023' (at least one, so the rise looks smaller)", 1 <= RU["early_rewritten"] <= RU["early"]["n"])
ok("'Llama ... later architectures take blocks from Llama' (Llama is the top lender)", RU["lenders"][0][0] == "Llama")
ok("'of those about architecture or training, x% are a design' (at least half)", (N["kind"].get("archtrain_design") or {}).get("pct") is not None and N["kind"]["archtrain_design"]["pct"] >= 50)
ok("95% interval brackets the share", ES["new_ci"]["lo"] <= a["origin"]["new_ev"]["controlled"]["pct"] <= ES["new_ci"]["hi"])
fl = N["flow"]
ok("claim flow adds up: kept + dropped = claims listed by one coder", fl["single_kept"] + fl["single_dropped"] == fl["single"])
ok("no near-duplicate claims inside a report", fl["near_duplicates"] == 0)
ok("'the two subsets differ in how the other claims divide' (difference of 15 points or more)", abs(N["first40"]["none"]["pct"] - N["added24"]["none"]["pct"]) >= 15)
sn = N["subset_none"]; dfin = N["first40"]["none"]["pct"] - N["added24"]["none"]["pct"]
ok("'both coders show this difference on their own' (same direction, 15 points or more)", all((sn[c]["first"] - sn[c]["other"]) * dfin > 0 and abs(sn[c]["first"] - sn[c]["other"]) >= 15 for c in "AB"))
ok("'the reports of <names>, which meet the rule, ran theirs on smaller models or on fewer training tokens than the largest model they release' (checked by hand 2026-12-08: ELECTRA p. 4 'same model size and training data as BERT-Base'; Mamba p. 32 'size 350M models at Chinchilla token counts'; Nemotron-H p. 6 Nemotron-H-8B against Nemotron-T-8B and p. 18 FP8 on 8B models, releases 56B, 47B and 8B p. 5; Kimi Linear p. 9 KDA test at 48B-A3B on 1.4T tokens, released checkpoint 5.7T tokens p. 10, hybrid-ratio ablation on the first scaling-law model p. 8; ProphetNet is '?' since round 3)",
   sorted(r["model"] for r in N["rows"] if r["items"]["N2_ablation"] is True) == ["electra", "kimi_linear", "mamba", "nemotron_h"])
ok("Rule 1 is '?' for ProphetNet: its own part is tested, its n-stream attention (A: ADAPTED, B: UNSTATED) is disputed and untested", R["prophetnet"]["items"]["N2_ablation"] == "?")
ok("'Rule 1 applies only to the <n> reports that present a part as their own' (reports without one are never met or not met)",
   sum(1 for r in N["rows"] if r["new"] > 0) == O["reports_with_new"] and all(r["items"]["N2_ablation"] in (None, "?") for r in N["rows"] if r["new"] == 0))
ok("'<k> for every such part and every part whose origin the coders dispute' (Rule 1 met, at least one, no more than those with any test)",
   1 <= O["reports_rule1_met"] <= O["reports_new_any"]["n"] and O["fig_c"]["every"] == O["reports_rule1_met"])
ok("Fig. 5c groups add up to the reports", sum(O["fig_c"].values()) == a["reports"])
ok("'the other reports can meet at most four' (no report without an own part has five)", all(r["met"] <= 4 for r in N["rows"] if r["new"] == 0))
ok("Table IV origin n is the number of claims both coders coded, which is every claim once coding is complete", OC["provisional"] or OC["n4"] == OC["items"])
ok("'from <p_own> to <q_own>% for the reports' own parts' (curves among own parts raise the share)", N["curves"]["own_pct_if"] >= O["new_ev"]["controlled"]["pct"])
ok("'From 2020 to 2023, <n> of the <d> new architectures (<pct>%)'", RU["early"]["pct"] == int(100 * RU["early"]["n"] / RU["early"]["d"] + 0.5))
ok("'half of the reports had more than <median> citations'", sum((x.get("citations") or 0) > VE["citations_median"] for x in VE["reports"].values()) * 2 >= len(VE["reports"]))
FR = json.load(open(T / "gen/frame.json"))
ok("'seven of the architectures carry no date'", FR["architectures"] - sum(RU["added"]) == 7)
ok("six Google reports in the frame", N["no_google"]["reports"] == a["reports"] - 6)
ok("'the reports present designs and results most often'", sorted(six, key=lambda k: -K["count"][k])[:2] == ["DESIGN", "RESULT"])
ok("no '[pending]' value in the text", "[pending]" not in body)
ok("'In each coder's list alone, the shares differ from these by at most <d> points' (small, so counting a claim both listed twice does not drive Fig. 5a)",
   K.get("lister_maxdiff_pooled") is not None and K["lister_maxdiff_pooled"] <= 6 and not K["provisional"])
_RV = json.load(open(D / "v2/report_versions.json"))["reports"]; _BIB = open(T / "refs.bib").read()
ok("'the references give the arXiv version that was coded' (each report's entry carries the version stamped on its coded PDF)",
   len(_RV) == 64 and all(f"arXiv:{i}v{v['version']}}}" in _BIB for i, v in _RV.items()))
KI = {x["id"]: x for x in json.load(open(D / "v2/kind.json"))["items"]}
TAB1 = {"DESIGN": ("K113", "K542"), "DATA_SCALE": ("K137", "K568"), "EFFICIENCY": ("K169", "K609"), "EVALUATION": ("K98", "K529"),
        "RESULT": ("K100", "K530"), "ACCESS": ("K129", "K560", "K131", "K559")}    # Mamba, StarCoder2, DeepSeek-V2, KOSMOS-2.5, Mistral 7B, OLMo (data and code; checkpoints)
for kd, ids in TAB1.items():
    ok(f"Table I example for {kd} ({', '.join(ids)}) has that kind for both coders", all(KI[i]["final"] == kd for i in ids))
# 3 style
BAN = r"\b(delve|crucial|pivotal|landscape|leverag\w*|comprehensive|notably|moreover|furthermore|underscor\w*|intricate|seamless\w*|realm|tapestry|paradigm|holistic|nuanced|robust\w*|shed light|plays? a (key|vital) role|in order to|it is worth noting|importantly|utiliz\w*|myriad|plethora|foster\w*|harness\w*|groundbreaking|cutting-edge|state-of-the-art|novel approach|rapidly evolving)\b"
plain = re.sub(r"\[@[^\]]*\]|\{\{[^}]*\}\}|@@.*?@@|\{[FTS]:\w+\}|\{#\w+\}", " ", md)
hits = sorted({m.group(0).lower() for m in re.finditer(BAN, plain, re.I)}); ok(f"no unwanted words {hits}", not hits)
ok("no em dash or en dash used as a dash in the prose", not re.search(r"—| – ", md))
ok("no semicolon outside citations and keywords", not re.search(r";", re.sub(r"\[@[^\]]*\]|^Keywords:.*$", "", md, flags=re.M)))
words = len(re.findall(r"[A-Za-z0-9'’\-]+", re.sub(r"\[@[^\]]*\]|\{\{[^}]*\}\}|@@.*?@@|\{[FTS]:\w+\}", " x ", md)))
print("words in sections:", words)
print("FAILED:" if fails else "all checks passed", fails if fails else ""); sys.exit(1 if fails else 0)
