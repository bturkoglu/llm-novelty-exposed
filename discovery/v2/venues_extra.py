"""Further records for later publication of the 64 reports: OpenAlex and Crossref, searched by title.
A hit counts when its title matches the report title (normalised, similarity >= 0.92) and it is a journal article or a
proceedings paper at a named venue (preprint servers and repositories do not count).
DBLP was tried first and answers automated requests with a bot check, so it is not used.
Cache: _cache/venues_extra64.json (merged by venues.py)."""
import json, re, ssl, time, pathlib, difflib, urllib.request, urllib.parse, certifi
CTX = ssl.create_default_context(cafile=certifi.where())
D = pathlib.Path(__file__).resolve().parent.parent
S = json.load(open(D / "sample.json")); META = json.load(open(D / "arxiv_meta.json"))
CACHE = D / "_cache/venues_extra64.json"; C = json.load(open(CACHE)) if CACHE.exists() else {}
norm = lambda s: re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()
REPO = re.compile(r"arxiv|corr|ssrn|zenodo|openreview|research square|biorxiv|medrxiv|hal |hal$|preprint|figshare|techrxiv|osf|datacite|semantic scholar|pubmed|europe pmc|doaj", re.I)
def get(url):
    last = None
    for k in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "ResearchOS/0.1 (academic research)"})
            return json.loads(urllib.request.urlopen(req, timeout=30, context=CTX).read())
        except Exception as e:
            last = e; time.sleep(5 * (k + 1))
    raise last
def openalex(title):
    r = get("https://api.openalex.org/works?" + urllib.parse.urlencode({"search": title, "per-page": 8})); best = None
    for w in r.get("results", []):
        sim = difflib.SequenceMatcher(None, norm(title), norm(w.get("title"))).ratio()
        if sim < 0.92: continue
        for loc in w.get("locations") or []:
            src = loc.get("source") or {}; name = src.get("display_name") or ""
            if src.get("type") in ("journal", "conference") and name and not REPO.search(name):
                c = {"source": "openalex", "venue": name, "year": w.get("publication_year"), "doi": (w.get("doi") or "").replace("https://doi.org/", ""), "sim": round(sim, 3), "id": w.get("id")}
                if best is None or c["sim"] > best["sim"]: best = c
    return best
def crossref(title):
    r = get("https://api.crossref.org/works?" + urllib.parse.urlencode({"query.bibliographic": title, "rows": 8})); best = None
    for w in r.get("message", {}).get("items", []):
        t = (w.get("title") or [""])[0]; sim = difflib.SequenceMatcher(None, norm(title), norm(t)).ratio()
        ven = (w.get("container-title") or [""])[0]
        if sim >= 0.92 and w.get("type") in ("journal-article", "proceedings-article") and ven and not REPO.search(ven):
            y = (w.get("issued", {}).get("date-parts") or [[None]])[0][0]
            c = {"source": "crossref", "venue": ven, "year": y, "doi": w.get("DOI", ""), "sim": round(sim, 3)}
            if best is None or c["sim"] > best["sim"]: best = c
    return best
for i in sorted(S["model_of"]):
    if i in C and "error" not in C[i]: continue
    title = " ".join(META[i]["title"].split()); rec = {"title": title}
    for name, fn in (("openalex", openalex), ("crossref", crossref)):
        try: rec[name] = fn(title)
        except Exception as e: rec[name] = None; rec["error"] = rec.get("error", "") + f"{name}: {str(e)[:80]} "
        time.sleep(1.2)
    C[i] = rec; json.dump(C, open(CACHE, "w"), indent=1, ensure_ascii=False)
hit = {i: (v.get("openalex") or v.get("crossref")) for i, v in C.items() if v.get("openalex") or v.get("crossref")}
print(len(C), "searched;", len(hit), "with a venue;", sum(1 for v in C.values() if "error" in v), "errors")
for i, h in sorted(hit.items()): print(i, f"{S['model_of'][i]:16}", h["source"][:5], "|", h["venue"][:60], h["year"], h["sim"])
