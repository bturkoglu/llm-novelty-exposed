"""KIND coding (protocol AMENDMENT-2b, 2026-12-08): what sort of thing each listed novelty claim says the report
adds. Items: every claim in A_verified and B_verified (all categories), claim text only. Two coders, rule-based final.
Usage: kind.py items | A | B | final"""
import os; import json, sys, time, shutil, tempfile, subprocess, pathlib, collections, concurrent.futures as cf
D = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(D)); sys.path.insert(0, os.environ.get("RESEARCHOS_ROOT", "."))
from agreement import kappa
OUT = D / "v2/kind"; ITEMS = D / "v2/kind_items.json"; BATCH = 100
KINDS = ["DESIGN", "DATA_SCALE", "EFFICIENCY", "EVALUATION", "RESULT", "ACCESS", "OTHER"]
SCHEMA = {"type": "object", "additionalProperties": False, "required": ["items"], "properties": {"items": {"type": "array", "items": {
    "type": "object", "additionalProperties": False, "required": ["id", "kind"],
    "properties": {"id": {"type": "string"}, "kind": {"type": "string", "enum": KINDS}}}}}}

def build_items():
    L = []
    for c in "AB":
        V = json.load(open(D / f"v2/{c}_verified.json"))["reports"]
        for i in sorted(V):
            for x in V[i]["claims"]:
                L.append({"id": f"K{len(L) + 1}", "lister": c, "arxiv": i, "category": x["category"], "claim": x["claim"]})
    json.dump(L, open(ITEMS, "w"), indent=1, ensure_ascii=False); print(len(L), "items")

def prompt(batch):
    from researchos.security.policy import wrap_untrusted, INJECTION_NOTICE
    body = "\n".join(f'{x["id"]}: {x["claim"]}' for x in batch)
    return f"{INJECTION_NOTICE}\n\nCode the KIND of each claim below per your instructions.\n\n" + wrap_untrusted(body, "claim list")

def run_codex(p):
    from researchos.llm.agents import load_agent
    from researchos.llm.backends import scrubbed_env
    agent = load_agent("kind-coder"); full = agent.body + "\n\n" + p
    with tempfile.TemporaryDirectory(prefix="ros-codex-") as cwd:
        sp, op = pathlib.Path(cwd) / "schema.json", pathlib.Path(cwd) / "out.json"; sp.write_text(json.dumps(SCHEMA))
        cmd = [shutil.which("codex"), "exec", "--sandbox", "read-only", "--skip-git-repo-check", "--ephemeral", "-m", "gpt-6.1-sol",
               "-c", 'model_reasoning_effort="high"', "--output-schema", str(sp), "-o", str(op), "-C", cwd, "-"]
        proc = subprocess.run(cmd, input=full, capture_output=True, text=True, env=scrubbed_env(), timeout=2700)
        if not op.exists(): raise RuntimeError(f"codex exec produced no output (rc={proc.returncode}): {proc.stderr[-400:]}")
        return json.loads(op.read_text()), {"backend": "codex_cli", "model": "gpt-6.1-sol", "agent": "kind-coder", "agent_version": agent.version}

def code_batch(coder, k, batch):
    from researchos.llm.backends import ClaudeCLI
    out = OUT / coder / f"batch{k:02d}.json"
    if out.exists(): return k, "cached"
    p = prompt(batch); last = None
    for attempt in range(3):
        try:
            if coder == "A":
                b = ClaudeCLI(); b.cfg = {**b.cfg, "max_budget_usd_per_call": 4.0, "timeout_s": 1500}
                res, info = b.run("kind-coder", p, SCHEMA, model="opus")
            else:
                res, info = run_codex(p)
            if sorted(x["id"] for x in res["items"]) != sorted(x["id"] for x in batch): raise RuntimeError("item ids differ")
            break
        except Exception as e:
            last = e; print(k, coder, "retry", attempt + 1, str(e)[:200], flush=True); time.sleep(30 * (attempt + 1))
    else:
        raise last
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"batch": k, "coding": res, "run_info": info}, indent=1, ensure_ascii=False)); return k, "ok"

def run(coder):
    L = json.load(open(ITEMS)); B = [L[s:s + BATCH] for s in range(0, len(L), BATCH)]
    with cf.ThreadPoolExecutor(3) as ex:
        futs = {ex.submit(code_batch, coder, k, b): k for k, b in enumerate(B)}
        for f in cf.as_completed(futs):
            try: print(*f.result(), flush=True)
            except Exception as e: print(futs[f], "FAIL", str(e)[:300], flush=True)

def final():
    L = json.load(open(ITEMS)); C = {}
    for c in "AB":
        C[c] = {x["id"]: x["kind"] for f in sorted((OUT / c).glob("batch*.json")) for x in json.load(open(f))["coding"]["items"]}
    prov = not all(len(C[c]) == len(L) for c in "AB")
    if prov and "--provisional" not in sys.argv: raise SystemExit(f"incomplete: { {c: len(C[c]) for c in 'AB'} }")
    for x in L:
        x["A"], x["B"] = C["A"].get(x["id"]), C["B"].get(x["id"])
        x["final"] = "PENDING" if None in (x["A"], x["B"]) else x["A"] if x["A"] == x["B"] else "DISPUTED"
    k, n, po = kappa([(x["A"], x["B"]) for x in L if None not in (x["A"], x["B"])]); fc = collections.Counter(x["final"] for x in L)
    out = {"provisional": prov, "agreement": {"kappa": k, "n": n, "agree": po}, "counts": {"final": dict(fc.most_common()),
           "A": dict(collections.Counter(x["A"] for x in L).most_common()), "B": dict(collections.Counter(x["B"] for x in L).most_common())},
           "pct": {kk: int(100 * v / len(L) + 0.5) for kk, v in fc.items()}, "n": len(L), "items": L}
    json.dump(out, open(D / "v2/kind.json", "w"), indent=1, ensure_ascii=False)
    print(json.dumps({kk: out[kk] for kk in ("agreement", "counts", "pct", "n")}, indent=1))

if __name__ == "__main__":
    w = sys.argv[1]
    if w == "items": build_items()
    elif w in ("A", "B"): run(w)
    elif w == "final": final()
