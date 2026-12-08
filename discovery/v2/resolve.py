"""Resolution pass for all 64 reports (AMENDMENT-1). Same task, prompt and rule as ../resolve.py: the resolver sees only
the disputed items, both coders' values and quotes, and the cited pages (+-1); it chooses the value the text supports
and gives a verbatim quote, which is checked again (quote check v2). Agreed values pass through unchanged.
Resolver: Google Gemini 4 Neon through the `agy` CLI (third family; the Bedrock route to xAI Grok 4.7 used for the first
40 is no longer available). Six of the 64 reports come from Google; they are flagged in the summary.
Output: v2/resolved/<arxiv>.json, v2/final_verified.json"""
import os; import json, sys, time, subprocess, tempfile, shutil, pathlib, concurrent.futures as cf
D = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(D)); sys.path.insert(0, os.environ.get("RESEARCHOS_ROOT", "."))
from researchos.security.policy import assert_allowed
from researchos.llm.backends import scrubbed_env
from agreement import FIELDS, align
import resolve as R1                      # build(), SYSTEM, SCHEMA, VALS, LOW (unchanged from the first pass)
from v2.quotes import page_sets, found
MODEL, EFFORT = "gemini-4-neon-xhigh", None
AGY = shutil.which("agy") or str(pathlib.Path.home() / ".local/bin/agy")

def call(prompt):
    full = R1.SYSTEM + "\n\nReturn only one JSON object that follows the given schema.\n\n" + prompt
    full = full.replace("\x00", "")          # PDF text can hold NUL bytes, which cannot be passed as an argument
    last = None
    for k in range(3):
        with tempfile.TemporaryDirectory(prefix="ros-agy-") as cwd:
            sp = pathlib.Path(cwd) / "schema.json"; sp.write_text(json.dumps(R1.SCHEMA))
            cmd = [AGY, "--model", MODEL, "--sandbox", "--output-format", "json", "--json-schema", str(sp),
                   "--print-timeout", "1500s", "-p", full]
            try:
                p = subprocess.run(cmd, capture_output=True, text=True, cwd=cwd, env=scrubbed_env(), timeout=1600)
                env_ = json.loads(p.stdout); obj = env_.get("structured_output")
                if isinstance(obj, dict) and "fields" in obj and "claims" in obj:
                    return obj, {"backend": "agy_cli", "model": MODEL, "usage": env_.get("usage"), "status": env_.get("status")}
                last = RuntimeError(f"no structured output (rc={p.returncode}): {p.stdout[:200]} {p.stderr[:200]}")
            except Exception as e:
                last = e
        time.sleep(20 * (k + 1))
    raise last

def resolve_one(arxiv, d, A, B):
    out = D / "v2/resolved" / f"{arxiv}.json"
    if out.exists(): return json.load(open(out))
    assert_allowed(["OPEN"], "external_llm")
    prompt, cl = R1.build(arxiv, d, A, B)
    res, info = call(prompt)
    out.parent.mkdir(parents=True, exist_ok=True)
    rec = {"arxiv": arxiv, "resolution": res, "items": [[i, k] for i, k, *_ in cl], "run_info": info}
    out.write_text(json.dumps(rec, indent=1, ensure_ascii=False)); print(arxiv, "resolved", flush=True); return rec

if __name__ == "__main__":
    A = json.load(open(D / "v2/A_verified.json"))["reports"]; B = json.load(open(D / "v2/B_verified.json"))["reports"]
    Dis = json.load(open(D / "v2/disagreements.json"))
    PROV = "--provisional" in sys.argv; ids = [x for x in sys.argv[1:] if not x.startswith("--")] or list(Dis)
    R = {}
    if PROV:                                   # no model call: assemble from what is cached, mark the rest as pending
        R = {i: json.load(open(D / "v2/resolved" / f"{i}.json")) for i in Dis if (D / "v2/resolved" / f"{i}.json").exists()}
    else:
        with cf.ThreadPoolExecutor(3) as ex:
            futs = {ex.submit(resolve_one, i, Dis[i], A[i], B[i]): i for i in ids}
            for f in cf.as_completed(futs):
                try: R[futs[f]] = f.result()
                except Exception as e: print(futs[f], "FAIL", str(e)[:300], flush=True)
        if len(R) < len(Dis): print("incomplete:", len(R), "of", len(Dis)); sys.exit(1)
    PEND = sorted(i for i in Dis if i not in R)
    final, stats = {}, {"fields_resolved": 0, "field_quote_fail": 0, "claims_resolved": 0, "claim_quote_fail": 0, "claims_not_kept": 0,
                        "fields_pending": 0, "claims_pending_pair": 0, "claims_pending_single": 0}
    ORD = {"seeds": ["NR", "ONE", "MULTI", "VAR"], "rerun": ["NR", "NO", "MIXED", "YES"], "scores_copied": ["NR", "NO", "MIXED", "YES"],
           "third_party": ["NO", "YES"], "data_disclosure": ["NONE", "PARTIAL", "FULL"], "tokens_disclosed": ["N", "Y"], "compute_disclosed": ["N", "Y"]}
    LEV = ["NO", "PARTIAL", "YES"]
    for i in sorted(A):
        a, d = A[i], Dis.get(i, {}); f = {k: a[k] for k in ("model", "is_release_report", "comparators", "renames")}
        f["renames_B"] = B[i]["renames"]
        for fld in FIELDS: f[fld] = a[fld]
        f["field_source"] = {fld: ("agreed" if a[fld] == B[i][fld] else "resolved") for fld in FIELDS}
        claims = []
        pairs, _, _ = align(a["claims"], B[i]["claims"])
        for x, y in pairs:
            if x["ablation"] == y["ablation"]: claims.append({**x, "source": "agreed"})
        claims += [{**c, "source": "A_nonARCH"} for c in a["claims"] if c["category"] not in ("ARCH", "TRAIN")]
        if i in R:
            PS = page_sets(i)
            for r in R[i]["resolution"]["fields"]:
                fld, val = r["field"], r["value"]
                if fld not in d or val not in R1.VALS[fld]: continue
                stats["fields_resolved"] += 1
                if val != R1.LOW[fld] and not found(r["quote"], r["page"], PS): val = R1.LOW[fld]; stats["field_quote_fail"] += 1
                f[fld] = val
            items = {iid: (kind, x, y) for iid, kind, x, y in R1.build(i, d, a, B[i])[1]}
            for r in R[i]["resolution"]["claims"]:
                if r["item_id"] not in items: continue
                if not r["keep"]: stats["claims_not_kept"] += 1; continue
                kind, x, _ = items[r["item_id"]]; ab = r["ablation"]; stats["claims_resolved"] += 1
                if ab in ("YES", "PARTIAL") and not found(r["quote"], r["page"], PS): ab = "NO"; stats["claim_quote_fail"] += 1
                claims.append({**x, "ablation": ab, "source": f"resolved:{kind}"})
        elif i in PEND:
            # PROVISIONAL stand-in until the third model has read this report: the lower of the two coders' values for a
            # disputed field, the lower level for a claim both coders list, and no claim that only one coder lists.
            f["pending"] = True
            for fld in d:
                if fld in FIELDS:
                    f[fld] = min(a[fld], B[i][fld], key=ORD[fld].index); f["field_source"][fld] = "pending_lower"; stats["fields_pending"] += 1
            for iid, kind, x, y in R1.build(i, d, a, B[i])[1]:
                if kind == "pair":
                    claims.append({**x, "ablation": min(x["ablation"], y["ablation"], key=LEV.index), "source": "pending_lower:pair"}); stats["claims_pending_pair"] += 1
                else: stats["claims_pending_single"] += 1
        f["claims"] = claims; final[i] = f
    json.dump({"coder": "final", "resolver": MODEL, "quote_check": "v2", "provisional": bool(PEND), "pending": PEND, "stats": stats, "reports": final},
              open(D / "v2/final_verified.json", "w"), indent=1)
    print(len(final), "reports;", stats, "| PROVISIONAL, pending:" if PEND else "| final", len(PEND) if PEND else "")
