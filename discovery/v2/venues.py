"""Later publication of the 64 reports at a peer-reviewed venue, from three kinds of record: the venue Semantic Scholar holds
for the arXiv id (report_meta64.json), the arXiv comment / journal-ref field (OAI cache), and a title match in OpenAlex or
Crossref (venues_extra.py). A report counts when any record names a reviewed venue. Reports with neither count as 'no venue recorded', which is a lower bound on later publication.
Output: v2/venues.json"""
import json, re, pathlib, xml.etree.ElementTree as ET
D = pathlib.Path(__file__).resolve().parent.parent
S = json.load(open(D / "sample.json")); M = json.load(open(D / "report_meta64.json"))
NS = {"a": "http://arxiv.org/OAI/arXiv/"}
PAT = re.compile(r"\b(ICLR|NeurIPS|Neurips|ICML|NAACL|EMNLP|ACL|COLM|AAAI|TACL|Briefings in Bioinformatics)\b[^.;,]*?(\d{4})?", re.I)
NOT_VENUE = {"", "arxiv.org", "corr"}
def stratum(i): y = 2000 + int(i[:2]); return "2020-2022" if y <= 2022 else str(y)
XP = D / "_cache/venues_extra64.json"; X = json.load(open(XP)) if XP.exists() else {}
out = {}
for i in sorted(S["model_of"]):
    m = ET.parse(D / f"_cache/arxiv_oai/{i}.xml").getroot().find(".//a:arXiv", NS)
    com = " ".join(((m.findtext("a:comments", default="", namespaces=NS) or "") + " " + (m.findtext("a:journal-ref", default="", namespaces=NS) or "")).split())
    mm = PAT.search(com) if re.search(r"accept|publish|appear|camera|ICLR|NeurIPS|ICML|NAACL|ACL \d{4}|Bioinformatics", com, re.I) else None
    s2 = (M["reports"][i].get("venue") or "").strip()
    s2v = s2 if s2.lower() not in NOT_VENUE else ""
    xh = (X.get(i) or {}).get("openalex") or (X.get(i) or {}).get("crossref") or {}
    out[i] = {"model": S["model_of"][i], "stratum": stratum(i), "s2_venue": s2v, "arxiv_comment_venue": mm.group(0).strip() if mm else "",
              "extra_venue": xh.get("venue", ""), "extra_source": xh.get("source", ""),
              "reviewed_venue": bool(s2v or mm or xh), "citations": M["reports"][i].get("citations")}
by = {}
for st in ["2020-2022", "2023", "2024", "2025", "2026"]:
    g = [v for v in out.values() if v["stratum"] == st]; by[st] = {"n": sum(v["reviewed_venue"] for v in g), "d": len(g)}
tot = {"n": sum(v["reviewed_venue"] for v in out.values()), "d": len(out)}
late = {"n": sum(by[s]["n"] for s in ["2023", "2024", "2025", "2026"]), "d": sum(by[s]["d"] for s in ["2023", "2024", "2025", "2026"])}
cit = sum(v["citations"] or 0 for v in out.values())
import statistics; med = int(statistics.median(v["citations"] or 0 for v in out.values()))
json.dump({"retrieved": M["retrieved"], "extra_searched": len(X), "reports": out, "by_year": by, "all": tot, "from2023": late, "early": by["2020-2022"],
           "citations_total": cit, "citations_median": med, "citations_floor": cit // 1000 * 1000, "citations_missing": sum(1 for v in out.values() if v["citations"] is None), "is_proxy": True}, open(D / "v2/venues.json", "w"), indent=1, ensure_ascii=False)
for i, v in out.items():
    if v["reviewed_venue"]: print(i, f"{v['model']:14}", "| S2:", v["s2_venue"][:40], "| arXiv:", v["arxiv_comment_venue"], "|", v["extra_source"][:5], v["extra_venue"][:40])
print(by, tot, late, "citations", cit)
