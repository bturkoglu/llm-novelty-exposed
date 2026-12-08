"""refs.bib for v12. Sources, all verified earlier or here against a registry:
(1) discovery/refs_verified.json + refs_authors_full.json + refs_published.json (the references of the first version);
(2) the 64 coded reports, from the arXiv OAI-PMH records in discovery/_cache/arxiv_oai (arXiv ids are DataCite DOIs).
Only keys cited in body.tex, figs/ and tables/ are written. Also writes gen/report_keys.json (model -> bib key)."""
import glob, json, re, pathlib, xml.etree.ElementTree as ET
T = pathlib.Path(__file__).resolve().parent; D = T.parent.parent / "discovery"
V = json.load(open(D / "refs_verified.json")); AU = json.load(open(D / "refs_authors_full.json"))
PUB = {k: v for k, v in json.load(open(D / "refs_published.json")).items() if v and k != "ouyang2022"}
S = json.load(open(D / "sample.json")); META = json.load(open(D / "arxiv_meta.json")); NS = {"a": "http://arxiv.org/OAI/arXiv/"}
YEAR = {"sorensen2015": 2015, "camacho2023": 2023, "weyland2010": 2012}
EXIST = {"llama": "touvron2023", "qwen2": "qwen2_2024", "qwen3": "qwen3_2025", "olmo2": "olmo2_2025", "mistral": "mistral2023", "falcon": "falcon2023",
         "gemma": "gemma2024", "mamba": "mamba2023", "mamba2": "mamba2_2024", "falcon_mamba": "falconmamba2024", "olmoe": "olmoe2024"}
RK = {m: EXIST.get(m, "rep_" + m) for m in S["model_of"].values()}
json.dump(RK, open(T / "gen/report_keys.json", "w"), indent=1)
def tex(s):
    s = (s or "").replace("‐", "-").replace("—", "---").replace("–", "--").replace("’", "'")
    for a, b in (("&", "\\&"), ("%", "\\%"), ("$", "\\$"), ("#", "\\#"), ("_", "\\_")): s = s.replace(a, b)
    return s
def authors(lst):
    out = []
    for fam, giv in lst:
        fam, giv = (fam or "").strip(), (giv or "").strip()
        if fam in (":", ""): continue
        if not giv: out.append("{" + tex(fam) + "}")
        elif giv in ("Team", "BigScience"): out.append("{" + tex(f"{giv} {fam}" if giv == "BigScience" else f"{fam} {giv}") + "}")
        else: out.append(f"{tex(fam)}, {tex(giv)}")
    return " and ".join(out)
FIX = {"2508.06471": {"5 Team": "GLM-4.5 Team"}}    # the arXiv record cuts the group name; the PDF's first page reads "GLM-4.5 Team"
def oai_authors(i):
    m = ET.parse(D / f"_cache/arxiv_oai/{i}.xml").getroot().find(".//a:arXiv", NS)
    L = [((a.findtext("a:keyname", namespaces=NS) or "").strip(), (a.findtext("a:forenames", namespaces=NS) or "").strip()) for a in m.findall(".//a:author", NS)]
    return [(FIX.get(i, {}).get(f, f), g) for f, g in L]
E = {}
for k, v in V.items():
    if not v.get("verified"): continue
    a = authors(AU[k]); t = tex(v["title"]); y = YEAR.get(k, v["year"]); p = PUB.get(k) or (v if v.get("registry") == "crossref" else None)
    if p and p.get("venue"):
        pages = (p.get("pages") or "").replace("-", "--")
        if k in ("sorensen2015", "camacho2023"):
            num = {"sorensen2015": "1", "camacho2023": "6"}[k]
            E[k] = f"@article{{{k},\n  author={{{a}}},\n  title={{{{{t}}}}},\n  journal={{{tex(p['venue'])}}},\n  volume={{{p.get('volume')}}},\n  number={{{num}}},\n  pages={{{pages}}},\n  year={{{y}}},\n  doi={{{p['doi']}}}\n}}\n"
        else:
            E[k] = f"@inproceedings{{{k},\n  author={{{a}}},\n  title={{{{{t}}}}},\n  booktitle={{{tex(p['venue'])}}},\n  pages={{{pages}}},\n  year={{{YEAR.get(k, p['year'])}}},\n  doi={{{p['doi']}}}\n}}\n"
    else:
        y = YEAR.get(k, 2000 + int(v["arxiv"][:2]))        # arXiv-only entries carry the year of first posting, read from the identifier
        E[k] = f"@misc{{{k},\n  author={{{a}}},\n  title={{{{{t}}}}},\n  year={{{y}}},\n  howpublished={{arXiv:{v['arxiv']}}}\n}}\n"
for k, v in json.load(open(D / "v2/refs_added.json")).items():     # references added in v12, resolved against Crossref or DataCite
    a = authors(v["authors"]); t = tex(v["title"])
    if v.get("venue"):
        E[k] = f"@inproceedings{{{k},\n  author={{{a}}},\n  title={{{{{t}}}}},\n  booktitle={{{tex(v['venue'])}}},\n  pages={{{v['pages'].replace('-', '--')}}},\n  year={{{v['year']}}},\n  doi={{{v['doi']}}}\n}}\n"
    else:
        E[k] = f"@misc{{{k},\n  author={{{a}}},\n  title={{{{{t}}}}},\n  year={{{2000 + int(v['arxiv'][:2])}}},\n  howpublished={{arXiv:{v['arxiv']}}}\n}}\n"
for k, v in json.load(open(D / "v2/refs_added_v13.json")).items():     # references added in v13, resolved against Crossref
    a_ = authors(v["authors"]); t_ = tex(v["title"])
    if v.get("registry") == "datacite":      # arXiv records (DataCite DOIs)
        E[k] = f"@misc{{{k},\n  author={{{a_}}},\n  title={{{{{t_}}}}},\n  year={{{v['year']}}},\n  howpublished={{arXiv:{v['arxiv']}}}\n}}\n"; continue
    pg = v["pages"].replace("-", "--")
    if v["type"] == "journal-article":
        E[k] = f"@article{{{k},\n  author={{{a_}}},\n  title={{{{{t_}}}}},\n  journal={{{tex(v['journal'])}}},\n  volume={{{v['volume']}}},\n  number={{{v['number']}}},\n  pages={{{pg}}},\n  year={{{v['year']}}},\n  doi={{{v['doi']}}}\n}}\n"
    else:
        E[k] = f"@inproceedings{{{k},\n  author={{{a_}}},\n  title={{{{{t_}}}}},\n  booktitle={{{tex(v['venue'])}}},\n  pages={{{pg}}},\n  year={{{v['year']}}},\n  doi={{{v['doi']}}}\n}}\n"
for i, m in S["model_of"].items():
    k = RK[m]
    if k in E: continue
    E[k] = f"@misc{{{k},\n  author={{{authors(oai_authors(i))}}},\n  title={{{{{tex(META[i]['title'])}}}}},\n  year={{{2000 + int(i[:2])}}},\n  howpublished={{arXiv:{i}}}\n}}\n"
RV = json.load(open(D / "v2/report_versions.json"))["reports"]     # the coded version, from the arXiv stamp on page 1 of each PDF
for i, m in S["model_of"].items():
    E[RK[m]] = E[RK[m]].replace(f"arXiv:{i}}}", f"arXiv:{i}v{RV[i]['version']}}}")
used = set()
for f in ["body.tex"] + glob.glob("tables/*.tex") + glob.glob("figs/*.tex"):
    try: txt = open(T / f).read()
    except FileNotFoundError: continue
    for mm in re.finditer(r"\\cite\{([^}]*)\}", txt): used |= {x.strip() for x in mm.group(1).split(",")}
missing = sorted(k for k in used if k not in E)
out = ['@IEEEtranBSTCTL{IEEEexample:BSTcontrol,\n  CTLuse_forced_etal = "yes",\n  CTLmax_names_forced_etal = "6",\n  CTLnames_show_etal = "3"\n}\n']
out += [E[k] for k in sorted(used) if k in E]
open(T / "refs.bib", "w").write("\n".join(out))
print(len(used), "keys cited;", len(E), "entries available; missing:", missing)
