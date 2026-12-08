"""sections/*.md -> body.tex (IEEEtran). Deterministic; no model involved.
Markers: [@key; @key] cites, {F:x}/{T:x}/{S:x} refs, @@FIG x@@ / @@TABLE x@@ floats, '{#label}' on headings.
Numbers: {{path}} is replaced by the value at that path in the data files (discovery/v2/numbers.json, agreement.json,
venues.json, gen/frame.json, gen/reuse.json); {{path|2}} formats with two decimals; {{path|w}} writes a small number as a word;
{{path|W}} the same with a capital. A missing path stops the build, so the text cannot drift from the data."""
import glob, json, re, sys, pathlib
T = pathlib.Path(__file__).resolve().parent; D = T.parent.parent / "discovery"
SRC = sys.argv[1] if len(sys.argv) > 1 else "final"
CTX = json.load(open(D / f"v2/numbers{'' if SRC == 'final' else '_' + SRC}.json"))
CTX["agree"] = json.load(open(D / "v2/agreement.json"))["all"]; CTX["venue"] = json.load(open(D / "v2/venues.json"))
CTX["frame"] = json.load(open(T / "gen/frame.json")); CTX["reuse"] = json.load(open(T / "gen/reuse.json"))
CTX["rc"] = json.load(open(D / "v2/resolver_compare.json"))
RK = json.load(open(T / "gen/report_keys.json"))
_ft = [f"{r['name']} [@{RK[r['model']]}]" for r in CTX["rows"] if r["items"]["N2_ablation"] is True]
CTX["all_tested_cited"] = (_ft[0] if len(_ft) == 1 else ", ".join(_ft[:-1]) + " and " + _ft[-1]) if _ft else "NONE"
WORDS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve", "thirteen", "fourteen",
         "fifteen", "sixteen", "seventeen", "eighteen", "nineteen", "twenty"]
USED = []
def val(m):
    path, _, fmt = m.group(1).partition("|"); v = CTX
    for p in path.strip().split("."):
        v = v[int(p)] if isinstance(v, list) else v[p]
    USED.append((path.strip(), v))
    if v is None: return "[pending]"          # only while a coding step is incomplete; check.py fails on it
    if fmt == "2": return f"{v:.2f}"
    if fmt in ("w", "W"):
        if fmt == "W" and not (isinstance(v, int) and 0 <= v <= 20): sys.exit(f"{path}={v}: a sentence would start with a numeral; rephrase it")
        s = WORDS[v] if isinstance(v, int) and 0 <= v <= 20 else str(v)
        return s.capitalize() if fmt == "W" else s
    if fmt == "k": return f"{v:,}"
    return str(v)
def fill(t): return re.sub(r"\{\{([^}]+)\}\}", val, t)

FIG = {  # name: (star, caption)
 "idea": (True, "Two ways to compare a new model. (a) A comparison of finished models changes many things at once. (b) A controlled comparison changes only the part that is claimed as new."),
 "flow": (False, "From the library to the coded reports."),
 "reuse": (False, "Reuse of code in the Hugging Face \\textit{transformers} library. (a) Language-model architectures added each year, by the date on their documentation pages, and those that take at least two of their three core blocks (attention, feed-forward, decoder layer) from another model. The 2026 bar ends on 13 November, and the seven architectures whose pages give no date are left out. (b) The models whose core blocks are reused most."),
 "llama": (True, "Five well-known open models next to Llama in the code of the transformers library. The numbered dots in the diagram mark the blocks that each model in the table changes."),
 "claims": (True, "What the reports present as new and whether they test it. (a) The kinds of all claims that the two coders listed. (b) Every square is one claim about architecture or training, grouped by whether the report presents the part as its own. (c) Every circle is one report, by whether it tests the parts of the architecture or training that it presents as its own."),
 "practice": (False, "Share of the {{all.reports}} reports with each feature."),
 "scorecard": (True, "The {{all.reports}} reports on the five measured rules, in order of their arXiv date."),
}
def esc(t):
    t = t.replace("\\", "\\textbackslash ")
    for a, b in (("&", "\\&"), ("%", "\\%"), ("#", "\\#"), ("_", "\\_"), ("$", "\\$"), ("~", "\\textasciitilde{}")):
        t = t.replace(a, b)
    t = t.replace("−", "$-$").replace("×", "$\\times$").replace("±", "$\\pm$").replace("≥", "$\\ge$").replace("→", "$\\rightarrow$").replace("κ", "$\\kappa$")
    t = re.sub(r'"([^"]+)"', r"``\1''", t)
    return t
def inline(t):
    t = esc(fill(t))
    t = re.sub(r"\s*\[((?:@[\w\-\\]+(?:;\s*)?)+)\]", lambda m: "~\\cite{" + ",".join(k.strip().lstrip("@").replace("\\_", "_") for k in m.group(1).split(";")) + "}", t)
    t = re.sub(r"\{F:(\w+)\}", r"Fig.~\\ref{fig:\1}", t)
    t = re.sub(r"\{T:(\w+)\}", r"Table~\\ref{tab:\1}", t)
    t = re.sub(r"\{S:(\w+)\}", r"Section~\\ref{sec:\1}", t)
    t = re.sub(r"\*\*([^*\n]+)\*\*", r"\\textbf{\1}", t)
    t = re.sub(r"\*([^*\n]+)\*", r"\\textit{\1}", t)
    return t
def fig(name):
    star, cap = FIG[name]; env = "figure*" if star else "figure"
    return f"\\begin{{{env}}}[!t]\n\\centering\n\\input{{figs/fig_{name}}}\n\\caption{{{fill(cap)}}}\\label{{fig:{name}}}\n\\end{{{env}}}\n"
def heading(cmd, text):
    m = re.search(r"\s*\{#(\w+)\}\s*$", text); lab = ""
    if m: lab = f"\\label{{sec:{m.group(1)}}}"; text = text[:m.start()]
    return f"\\{cmd}{{{esc(text.strip())}}}{lab}\n"
out, para = [], []
def flush():
    global para
    if not para: return
    txt = " ".join(p.strip() for p in para); para = []
    if txt.startswith("Key findings."):
        body = inline(txt[len("Key findings."):].strip())
        body = re.sub(r"\s*\((\d)\)\s", r"\\par\\noindent\\textbf{(\1)}\\enspace ", body)
        out.append("\\begin{keyfindings}\n" + (body[4:] if body.startswith("\\par") else body) + "\n\\end{keyfindings}\n"); return
    out.append(inline(txt) + "\n")
lines = []
for f in sorted(glob.glob(str(T.parent / "sections/*.md"))):
    lines += open(f).read().split("\n") + [""]
i = 0
while i < len(lines):
    L = lines[i]
    if L.startswith("# "): i += 1; continue
    if L.startswith("<!--"): i += 1; continue
    if L.startswith("## Abstract"): flush(); out.append("\\begin{abstract}"); i += 1; continue
    if L.startswith("Keywords:"):
        flush(); out.append("\\end{abstract}\n\\begin{IEEEkeywords}\n" + esc(L[9:].strip()).replace(";", ",") + ".\n\\end{IEEEkeywords}\n"); i += 1; continue
    m = re.match(r"^## Appendix[.:]\s+(.*)", L)
    if m: flush(); out.append(f"\\appendix[{esc(m.group(1).strip())}]\n"); i += 1; continue
    m = re.match(r"^## ([IVX]+)\.\s+(.*)", L)
    if m: flush(); out.append(heading("section", m.group(2))); i += 1; continue
    m = re.match(r"^## (.*)", L)
    if m: flush(); out.append(f"\\section*{{{esc(m.group(1).strip())}}}\n"); i += 1; continue
    m = re.match(r"^### [A-Z]\.\s+(.*)", L)
    if m: flush(); out.append(heading("subsection", m.group(1))); i += 1; continue
    m = re.match(r"^@@TABLE (\w+)@@", L)
    if m: flush(); out.append(f"\\input{{tables/tab_{m.group(1)}}}\n"); i += 1; continue
    m = re.match(r"^@@FIG (\w+)@@", L)
    if m: flush(); out.append(fig(m.group(1))); i += 1; continue
    if re.match(r"^\d+\.\s", L):
        flush(); items = []
        while i < len(lines) and re.match(r"^\d+\.\s", lines[i]):
            items.append(re.sub(r"^\d+\.\s+", "", lines[i])); i += 1
        out.append("\\begin{enumerate}\n" + "\n".join("\\item " + inline(x) for x in items) + "\n\\end{enumerate}\n"); continue
    if not L.strip(): flush(); i += 1; continue
    para.append(L); i += 1
flush()
b = "\n".join(out)
open(T / "body.tex", "w").write(b)
json.dump(USED, open(T / "gen/numbers_used.json", "w"), indent=0)
pend = (CTX.get("pending") or {}).get("n", 0) if SRC == "final" else -1
parts = []
if pend > 0: parts.append(f"{pend} of {CTX['all']['reports']} reports still await the third model")
if pend < 0: parts.append(f"coder {SRC} alone")
if (CTX.get("origin_coding") or {}).get("pending"): parts.append(f"the second coder has not yet coded the origin in {CTX['origin_coding']['pending']} reports")
if (CTX.get("kind") or {}).get("provisional"): parts.append("the second coder has not yet coded the kinds")
note = "" if not parts else "DRAFT. Numbers are provisional: " + ", and ".join(parts) + "."
open(T / "gen/draft.tex", "w").write("\\newcommand{\\draftnote}{" + note + "}\n")
print(len(b), "chars;", b.count("\\cite{"), "cite cmds;", b.count("\\ref{"), "refs;", b.count("\\input{"), "inputs;", len(USED), "numbers from data; source:", SRC)
