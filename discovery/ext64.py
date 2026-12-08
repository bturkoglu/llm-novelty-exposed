"""Extension of Step 3 from the 40-report sample to all 64 eligible reports (protocol AMENDMENT-1, 2026-12-04).
The 24 added reports are the replacement queues of sample.json, i.e. every eligible report that was not drawn.
Same instructions (novelty-coder), same page-numbered text, same schema, same quote check as the first 40.
Coder A: claude -p, model opus (as before). Coder B: OpenAI gpt-6.1-sol through `codex exec` (ChatGPT subscription),
the route the protocol named originally; the first 40 used the same model through Bedrock (D-071), which is no
longer used. Usage: ext64.py fetch | A | B [arxiv ...]"""
import os; import json, sys, time, ssl, subprocess, tempfile, shutil, pathlib, urllib.request, concurrent.futures as cf
sys.path.insert(0, os.environ.get("RESEARCHOS_ROOT", "."))
HERE = pathlib.Path(__file__).parent
S = json.load(open(HERE / "sample.json"))
ADDED = [i for v in S["strata"].values() for i in v["replacement_queue"]]
B_MODEL, B_EFFORT = "gpt-6.1-sol", "high"

def fetch():
    import certifi
    from researchos.security.policy import classify_license
    ctx = ssl.create_default_context(cafile=certifi.where()); meta = json.load(open(HERE / "arxiv_meta.json"))
    d = HERE / "_cache/reports"; man = json.load(open(HERE / "reports_manifest.json")); have = {m["arxiv"] for m in man}
    for i in ADDED:
        pdf, txt = d / f"{i}.pdf", d / f"{i}.txt"
        if not pdf.exists():
            req = urllib.request.Request(f"https://arxiv.org/pdf/{i}", headers={"User-Agent": "ResearchOS/0.1 (academic research)"})
            for k in range(4):
                try: pdf.write_bytes(urllib.request.urlopen(req, context=ctx, timeout=120).read()); break
                except Exception as e: print("retry", i, e, flush=True); time.sleep(10 * (k + 1))
            time.sleep(4)
        ok = pdf.exists() and pdf.read_bytes()[:4] == b"%PDF"
        if ok and not txt.exists(): subprocess.run(["pdftotext", "-layout", str(pdf), str(txt)], check=False)
        pages = txt.read_text(errors="replace").count("\f") if txt.exists() else 0
        ac = classify_license(meta[i]["license"], "arxiv")
        if i not in have:
            man.append({"arxiv": i, "model": S["model_of"][i], "pdf_ok": ok, "pages": pages, "license": meta[i]["license"],
                        "access_class": ac, "source": "arxiv"})
        print(i, S["model_of"][i], ok, pages, ac, flush=True)
    json.dump(man, open(HERE / "reports_manifest.json", "w"), indent=1); print(len(man), "reports in manifest")

def run_codex(p):
    from researchos.llm.agents import load_agent
    from researchos.llm.backends import scrubbed_env
    from researchos.util import now_iso, sha256_text
    from code_reports import SCHEMA
    agent = load_agent("novelty-coder"); binary = shutil.which("codex"); full = agent.body + "\n\n" + p
    with tempfile.TemporaryDirectory(prefix="ros-codex-") as cwd:
        sp, op = pathlib.Path(cwd) / "schema.json", pathlib.Path(cwd) / "out.json"; sp.write_text(json.dumps(SCHEMA))
        cmd = [binary, "exec", "--sandbox", "read-only", "--skip-git-repo-check", "--ephemeral", "-m", B_MODEL,
               "-c", f'model_reasoning_effort="{B_EFFORT}"', "--output-schema", str(sp), "-o", str(op), "-C", cwd, "-"]
        proc = subprocess.run(cmd, input=full, capture_output=True, text=True, env=scrubbed_env(), timeout=2700)
        if not op.exists(): raise RuntimeError(f"codex exec produced no output (rc={proc.returncode}): {proc.stderr[-400:]}")
        out = json.loads(op.read_text())
    ver = subprocess.run([binary, "--version"], capture_output=True, text=True).stdout.strip()
    return out, {"backend": "codex_cli", "model": B_MODEL, "reasoning_effort": B_EFFORT, "agent": "novelty-coder",
                 "agent_version": agent.version, "prompt_sha256": sha256_text(full), "timestamp": now_iso(), "tool_version": ver}

def run(coder, arxiv):
    from researchos.llm.backends import ClaudeCLI
    from researchos.security.policy import assert_allowed
    from code_reports import SCHEMA, prompt
    out = HERE / "coding" / coder / f"{arxiv}.json"
    if out.exists(): return arxiv, "cached"
    man = {m["arxiv"]: m for m in json.load(open(HERE / "reports_manifest.json"))}
    assert_allowed([man[arxiv]["access_class"]], "external_llm")
    model = S["model_of"][arxiv]; last = None
    for attempt in range(3):
        try:
            if coder == "A":
                b = ClaudeCLI(); b.cfg = {**b.cfg, "max_budget_usd_per_call": 6.0, "timeout_s": 1500}
                obj_, info = b.run("novelty-coder", prompt(arxiv, model), SCHEMA, model="opus")
            else:
                obj_, info = run_codex(prompt(arxiv, model))
            break
        except Exception as e:
            last = e; time.sleep(20 * (attempt + 1))
    else:
        raise last
    out.write_text(json.dumps({"arxiv": arxiv, "model": model, "coding": obj_, "run_info": info}, indent=1, ensure_ascii=False))
    return arxiv, "ok"

if __name__ == "__main__":
    what = sys.argv[1]
    if what == "fetch": fetch(); sys.exit()
    ids = sys.argv[2:] or ADDED
    with cf.ThreadPoolExecutor(3) as ex:
        futs = {ex.submit(run, what, i): i for i in ids}
        for f in cf.as_completed(futs):
            try: print(*f.result(), flush=True)
            except Exception as e: print(futs[f], "FAIL", str(e)[:300], flush=True)
