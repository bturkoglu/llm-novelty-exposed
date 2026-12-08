"""Readable CSV tables for the public release (v2.0.0), written from the coded data. No network, no model calls.
Usage: release_tables.py [out_dir]   (default: <repo>/tables)
  Table_S1_frame.csv         the 171 architectures of the transformers snapshot, the linked paper and why it was kept or left out
  Table_S2_claims.csv        the final novelty claims of the 64 reports: page, quote, evidence, origin (both coders + final), kind
  Table_S3_kind.csv          all 881 claims in the two coders' lists with each coder's kind and the final kind
  Table_S4_reports.csv       report-level coding of the 64 reports, arXiv version coded, later venue
  Table_S5_library_reuse.csv core blocks (attention, feed-forward, decoder layer) each architecture takes from another model"""
import csv, json, sys, pathlib
D = pathlib.Path(__file__).resolve().parent.parent
OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else D.parent / "tables"
OUT.mkdir(parents=True, exist_ok=True)
J = lambda p: json.load(open(D / p, encoding="utf-8"))
EV = {"YES": "controlled", "PARTIAL": "confounded", "NO": "none", "NA": "not assessed"}

def write(name, cols, rows):
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(cols); w.writerows(rows)
    print(f"{name}: {len(rows)} rows")

E = J("eligibility.json")
write("Table_S1_frame.csv", ["architecture", "added_to_library", "arxiv", "title", "year", "status", "reason"],
      [[e["model"], e.get("added", ""), e.get("arxiv") or "", e.get("title") or "", e.get("year") or "", e["status"], e.get("reason", "")] for e in E])

F = J("v2/final_verified.json")["reports"]; O = J("v2/origin.json")["reports"]; K = J("v2/kind.json")["items"]
oidx = {(i, it["claim"], it["page"]): it for i, L in O.items() for it in L}
kidx = {}
for it in K: kidx.setdefault((it["arxiv"], it["claim"]), it)
rows = []
for i in sorted(F):
    for n, c in enumerate(F[i]["claims"], 1):
        o = oidx.get((i, c["claim"], c["page"])) if c["category"] in ("ARCH", "TRAIN") else None
        k = kidx.get((i, c["claim"]), {})
        rows.append([i, F[i]["model"], n, c["category"], c["claim"], c["page"], c["quote"],
                     EV.get(c["ablation"], c["ablation"]), c.get("ablation_quote", ""), c.get("ablation_page") or "",
                     c.get("source", ""), (o or {}).get("A") or "", (o or {}).get("B") or "", (o or {}).get("final") or "",
                     k.get("final", "")])
write("Table_S2_claims.csv", ["arxiv", "architecture", "claim_no", "category", "claim", "page", "quote", "evidence",
      "evidence_quote", "evidence_page", "source", "origin_coder_A", "origin_coder_B", "origin_final", "kind"], rows)

write("Table_S3_kind.csv", ["item", "lister", "arxiv", "category", "claim", "kind_coder_A", "kind_coder_B", "kind_final"],
      [[it["id"], it["lister"], it["arxiv"], it["category"], it["claim"], it["A"], it["B"], it["final"]] for it in K])

VER = J("v2/report_versions.json")["reports"]; VEN = J("v2/venues.json")["reports"]
FIELDS = ["seeds", "rerun", "scores_copied", "third_party", "data_disclosure", "tokens_disclosed", "compute_disclosed"]
rows = []
for i in sorted(F):
    r = F[i]; v = VEN.get(i, {})
    rows.append([i, r["model"], VER[i]["version"], len(r["claims"]), sum(c["category"] in ("ARCH", "TRAIN") for c in r["claims"]),
                 len(r.get("comparators", []))] + [r.get(f, "") for f in FIELDS] +
                [";".join(f"{f}={r.get('field_source', {}).get(f, '')}" for f in FIELDS),
                 "yes" if v.get("reviewed_venue") else "no", v.get("extra_venue") or v.get("s2_venue") or v.get("arxiv_comment_venue") or "",
                 v.get("citations", "")])
write("Table_S4_reports.csv", ["arxiv", "architecture", "arxiv_version_coded", "claims", "claims_arch_or_train", "comparators"]
      + FIELDS + ["field_source", "later_reviewed_venue", "venue", "citations_semantic_scholar_2026_12_04"], rows)

T = J("timeline.json")
write("Table_S5_library_reuse.csv", ["architecture", "added_to_library", "modular_file", "core_blocks_taken", "taken_from", "parents"],
      [[t["model"], t.get("added", ""), t.get("modular", ""), t.get("n_core_borrowed", 0),
        ";".join(f"{b}<-{m}" for b, m in sorted((t.get("core_borrowed") or {}).items())),
        ";".join(sorted(t.get("parents") or {}))] for t in T])
