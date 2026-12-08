"""ORIGIN coding (protocol AMENDMENT-2, 2026-12-08): where each architecture or training claim comes from, as the
report presents it (OWN, ADAPTED, ADOPTED, UNSTATED). Two coders, blind to the evidence level and to each other,
quote check v2, final value by rule without a third model.
Usage: origin.py items | A [arxiv ...] | B [arxiv ...] | final"""
import os; import json, sys, time, shutil, tempfile, subprocess, pathlib, collections, concurrent.futures as cf
D = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(D)); sys.path.insert(0, os.environ.get("RESEARCHOS_ROOT", "."))
from agreement import align, kappa
from code_reports import pages
from v2.quotes import page_sets, found

OUT = D / "v2/origin"; ITEMS = D / "v2/origin_items.json"
LEVELS = ["OWN", "ADAPTED", "ADOPTED", "UNSTATED"]; NEW = {"OWN", "ADAPTED"}
B_MODEL, B_EFFORT = "gpt-6.1-sol", "high"
SCHEMA = {"type": "object", "additionalProperties": False, "required": ["items"], "properties": {"items": {"type": "array", "items": {
    "type": "object", "additionalProperties": False, "required": ["id", "origin", "quote", "page", "source", "note"],
    "properties": {"id": {"type": "string"}, "origin": {"type": "string", "enum": LEVELS}, "quote": {"type": "string"},
                   "page": {"type": "integer"}, "source": {"type": "string"}, "note": {"type": "string"}}}}}}

def build_items():
    A = json.load(open(D / "v2/A_verified.json"))["reports"]; B = json.load(open(D / "v2/B_verified.json"))["reports"]
    out = {}
    for i in sorted(A):
        pairs, oa, ob = align(A[i]["claims"], B[i]["claims"]); L = []
        for kind, cs in (("pair", [x for x, _ in pairs]), ("A_only", oa), ("B_only", ob)):
            for c in cs:
                L.append({"id": f"C{len(L) + 1}", "kind": kind, "category": c["category"], "claim": c["claim"], "page": c["page"], "quote": c["quote"]})
        if L: out[i] = {"model": A[i]["model"], "items": L}
    json.dump(out, open(ITEMS, "w"), indent=1, ensure_ascii=False)
    print(sum(len(v["items"]) for v in out.values()), "items in", len(out), "reports")

def prompt(arxiv, rec):
    from researchos.security.policy import wrap_untrusted, INJECTION_NOTICE
    body = "\n\n".join(f"=== PAGE {k} ===\n{p}" for k, p in enumerate(pages(arxiv), 1) if p)
    lines = "\n".join(f'{it["id"]} [{it["category"]}, p. {it["page"]}] {it["claim"]}' for it in rec["items"])
    return (f"{INJECTION_NOTICE}\n\nReport: arXiv:{arxiv} (HF transformers architecture '{rec['model']}').\n"
            f"Code the ORIGIN of each claim below per your instructions. Page numbers are the '=== PAGE n ===' markers.\n\n"
            f"Claims:\n{lines}\n\n" + wrap_untrusted(body, f"arXiv:{arxiv}"))

def run_codex(p):
    from researchos.llm.agents import load_agent
    from researchos.llm.backends import scrubbed_env
    from researchos.util import now_iso, sha256_text
    agent = load_agent("origin-coder"); binary = shutil.which("codex"); full = agent.body + "\n\n" + p
    with tempfile.TemporaryDirectory(prefix="ros-codex-") as cwd:
        sp, op = pathlib.Path(cwd) / "schema.json", pathlib.Path(cwd) / "out.json"; sp.write_text(json.dumps(SCHEMA))
        cmd = [binary, "exec", "--sandbox", "read-only", "--skip-git-repo-check", "--ephemeral", "-m", B_MODEL,
               "-c", f'model_reasoning_effort="{B_EFFORT}"', "--output-schema", str(sp), "-o", str(op), "-C", cwd, "-"]
        proc = subprocess.run(cmd, input=full, capture_output=True, text=True, env=scrubbed_env(), timeout=2700)
        if not op.exists(): raise RuntimeError(f"codex exec produced no output (rc={proc.returncode}): {proc.stderr[-400:]}")
        out = json.loads(op.read_text())
    return out, {"backend": "codex_cli", "model": B_MODEL, "reasoning_effort": B_EFFORT, "agent": "origin-coder",
                 "agent_version": agent.version, "prompt_sha256": sha256_text(full), "timestamp": now_iso()}

def code_one(coder, arxiv, rec):
    from researchos.security.policy import assert_allowed
    from researchos.llm.backends import ClaudeCLI
    out = OUT / coder / f"{arxiv}.json"
    if out.exists(): return arxiv, "cached"
    man = {m["arxiv"]: m for m in json.load(open(D / "reports_manifest.json"))}
    assert_allowed([man[arxiv]["access_class"]], "external_llm")
    p = prompt(arxiv, rec); last = None
    for attempt in range(3):
        try:
            if coder == "A":
                b = ClaudeCLI(); b.cfg = {**b.cfg, "max_budget_usd_per_call": 8.0, "timeout_s": 1800}
                res, info = b.run("origin-coder", p, SCHEMA, model="opus")
            else:
                res, info = run_codex(p)
            ids = [it["id"] for it in rec["items"]]
            if sorted(x["id"] for x in res["items"]) != sorted(ids): raise RuntimeError(f"item ids differ: {[x['id'] for x in res['items']]} vs {ids}")
            break
        except Exception as e:
            last = e; print(arxiv, coder, "retry", attempt + 1, str(e)[:200], flush=True); time.sleep(30 * (attempt + 1))
    else:
        raise last
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"arxiv": arxiv, "coding": res, "run_info": info}, indent=1, ensure_ascii=False))
    return arxiv, "ok"

def run(coder, ids):
    I = json.load(open(ITEMS)); ids = ids or list(I)
    with cf.ThreadPoolExecutor(4 if coder == "A" else 3) as ex:
        futs = {ex.submit(code_one, coder, i, I[i]): i for i in ids}
        for f in cf.as_completed(futs):
            try: print(*f.result(), flush=True)
            except Exception as e: print(futs[f], "FAIL", str(e)[:300], flush=True)

def checked(coder, arxiv, PS):
    """Codes of one coder for one report after quote check v2: {item id: (level, source, quote, page)}.
    A report the coder has not yet coded gives None (only with --provisional)."""
    f_ = OUT / coder / f"{arxiv}.json"
    if not f_.exists():
        if PROV: return None, 0, 0
        raise SystemExit(f"coder {coder} has not coded {arxiv}; run origin.py {coder} first or use --provisional")
    d = json.load(open(f_))["coding"]["items"]; r, fail = {}, 0
    for x in d:
        lev = x["origin"]
        if lev != "UNSTATED" and not found(x["quote"], x["page"], PS): lev = "UNSTATED"; fail += 1
        r[x["id"]] = (lev, x["source"], x["quote"], x["page"])
    return r, fail, len(d)

def final():
    I = json.load(open(ITEMS)); res, pairs4, pairs2, qc, pend = {}, [], [], {"A": [0, 0], "B": [0, 0]}, []
    E = (None, "", "", 0)
    for i, rec in I.items():
        PS = page_sets(i); C = {}
        for c in "AB":
            C[c], f, n = checked(c, i, PS); qc[c][0] += n; qc[c][1] += f
        if C["A"] is None or C["B"] is None: pend.append(i)
        res[i] = []
        for it in rec["items"]:
            ca, cb = (C["A"] or {}).get(it["id"], E), (C["B"] or {}).get(it["id"], E); a, b = ca[0], cb[0]
            if a is None or b is None: fin = "PENDING"
            else:
                pairs4.append((a, b)); pairs2.append((a in NEW, b in NEW))
                fin = "NEW" if a in NEW and b in NEW else "NOT_NEW" if a not in NEW and b not in NEW else "DISPUTED"
            res[i].append({**it, "A": a, "B": b, "final": fin, "A_source": ca[1], "B_source": cb[1],
                           "A_quote": ca[2], "A_page": ca[3], "B_quote": cb[2], "B_page": cb[3]})
    k4, n4, p4 = kappa(pairs4); k2, n2, p2 = kappa(pairs2)
    out = {"provisional": bool(pend), "pending": pend, "agreement": {"four_levels": {"kappa": k4, "n": n4, "agree": p4}, "called_new": {"kappa": k2, "n": n2, "agree": p2}},
           "quote_check": {c: {"checked": v[0], "not_found": v[1]} for c, v in qc.items()},
           "counts": {c: dict(collections.Counter(x[c] for v in res.values() for x in v)) for c in ("A", "B", "final")}, "reports": res}
    json.dump(out, open(D / "v2/origin.json", "w"), indent=1, ensure_ascii=False)
    print(json.dumps({k: out[k] for k in ("agreement", "quote_check", "counts")}, indent=1))

PROV = "--provisional" in sys.argv
if __name__ == "__main__":
    w = sys.argv[1]
    if w == "items": build_items()
    elif w in ("A", "B"): run(w, sys.argv[2:])
    elif w == "final": final()
