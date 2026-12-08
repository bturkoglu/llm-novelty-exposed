"""Later publication venue and citation count of the 64 eligible reports (added 2026-12-04, AMENDMENT-1).
Source: Semantic Scholar Graph API /paper/batch by arXiv id (anonymous). Citation counts are an open-metric proxy
(is_proxy) on the retrieval date; the venue is what Semantic Scholar records, checked against the arXiv comment.
Output: report_meta64.json. Only public arXiv identifiers are sent."""
import json, time, ssl, urllib.request, pathlib, datetime, certifi
ctx = ssl.create_default_context(cafile=certifi.where())
s = json.load(open("sample.json")); ids = sorted(s["model_of"])
raw = pathlib.Path("_cache/s2_batch64.json")
if not raw.exists():
    url = "https://api.semanticscholar.org/graph/v1/paper/batch?fields=title,year,venue,publicationVenue,publicationTypes,journal,externalIds,citationCount,influentialCitationCount,publicationDate"
    body = json.dumps({"ids": [f"ARXIV:{i}" for i in ids]}).encode()
    for k in range(6):
        try:
            req = urllib.request.Request(url, data=body, headers={"User-Agent": "ResearchOS/0.1 (academic research)", "Content-Type": "application/json"})
            raw.write_bytes(urllib.request.urlopen(req, context=ctx, timeout=90).read()); break
        except Exception as e:
            print("retry", k, e, flush=True); time.sleep(20 * (k + 1))
R = json.load(open(raw)); out = {}
for i, r in zip(ids, R):
    if not r: out[i] = {"model": s["model_of"][i], "found": False}; continue
    pv = r.get("publicationVenue") or {}; ex = r.get("externalIds") or {}
    out[i] = {"model": s["model_of"][i], "found": True, "title": r.get("title"), "s2_year": r.get("year"), "venue": r.get("venue") or "",
              "venue_type": pv.get("type"), "venue_name": pv.get("name"), "pub_types": r.get("publicationTypes"),
              "doi": ex.get("DOI"), "acl": ex.get("ACL"), "dblp": ex.get("DBLP"), "citations": r.get("citationCount"),
              "influential": r.get("influentialCitationCount"), "is_proxy": True}
json.dump({"retrieved": datetime.date.today().isoformat(), "source": "Semantic Scholar Graph API /paper/batch", "reports": out},
          open("report_meta64.json", "w"), indent=1, ensure_ascii=False)
for i, v in out.items():
    print(i, f"{v['model']:16}", v.get("citations"), "|", (v.get("venue") or "")[:38], "|", v.get("venue_type"), "|", v.get("doi"), "|", v.get("acl"), "|", (v.get("dblp") or "")[:30])
print(sum(1 for v in out.values() if v.get("found")), "found;", sum(v.get("citations") or 0 for v in out.values()), "citations in total")
