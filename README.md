# LLMs Exposed: data, coding and scripts

[![arXiv](https://img.shields.io/badge/arXiv-2611.20003-b31b1b.svg)](https://arxiv.org/abs/2611.20003)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24340454.svg)](https://doi.org/10.5281/zenodo.24340454)
[![Dataset on HF](https://img.shields.io/badge/%F0%9F%A4%97-Dataset-yellow)](https://huggingface.co/datasets/bturkoglu/llm-novelty-exposed)

Supplementary material for

> Bahaeddin Türkoğlu. **LLMs Exposed: Innovation, Reproducibility, and Transparency in Technical Reports.**
> arXiv:2611.20003, 2026. https://arxiv.org/abs/2611.20003

Release v2.0.0 belongs to the second arXiv version. It covers all 64 release reports, from 2020 to 2026, linked from the
documentation of the Hugging Face `transformers` library. Two language models from different developers (Claude Opus 5.5
and GPT-6.1 Sol) coded every report, and a third (Gemini 4 Neon) settled their disagreements. A script checked every quote
against the report text. No human has yet checked the coded values. Release v1.0.0 holds the first arXiv version
(40 sampled reports).

Everything is here: the list of architectures, the reports and why papers were left out, the coding protocol and the
coder instructions, every coder's raw and checked output with quotes and pages, the settled coding, the agreement
analysis, the code comparison, and the source of the paper. Every number and table in the paper is written by a script
from these files.

## What is in it

| Path | Content |
|---|---|
| `tables/Table_S1_frame.csv` | the 171 language-model architectures of `transformers` (commit 0d7a621, 13 November 2026), the linked paper, and why it was kept or left out |
| `tables/Table_S2_claims.csv` | the 405 final novelty claims of the 64 reports: page, quote, evidence level, origin (both coders and final), kind |
| `tables/Table_S3_kind.csv` | the 881 claims in the two coders' lists, with each coder's kind and the final kind |
| `tables/Table_S4_reports.csv` | report-level coding: training runs, reruns, third-party evaluation, data, tokens, compute; the arXiv version coded; later venue and citations |
| `tables/Table_S5_library_reuse.csv` | the core blocks (attention, feed-forward, decoder layer) that each architecture takes from another model |
| `protocol/` | the coding protocol with its amendments, and the exact instructions of the three coding tasks |
| `discovery/` | all scripts and data. `coding/`: first coding pass of both coders. `v2/`: this version (quote check, third model, origin and kind coding, all counts in `v2/numbers.json`). `v1_sample40/`: the first version, frozen |
| `paper/` | the source of the paper (`sections/*.md` with number placeholders, `tex/` with the build) |

The report PDFs are not redistributed. Each report is identified by its arXiv number and version (`discovery/v2/report_versions.json`).

## Checking the numbers (no network, no model calls)

```sh
python3 discovery/v2/agreement.py          # agreement between the two coders
python3 discovery/v2/kind.py final         # kind of each claim, final values
python3 discovery/v2/summarize.py final    # every count in the paper -> discovery/v2/numbers.json
python3 discovery/v2/venues.py             # later publication of the reports
python3 discovery/v2/release_tables.py     # the CSV tables above
cd paper/tex && ./build.sh && python3 check.py   # the paper from the data, then 64 checks of the text against the data
```

Before release these commands were run on a fresh copy of this repository, in a new Python 3.15 environment with only the
standard library and without network access. Each rewrote its output files byte for byte. `build.sh` also needs
[Tectonic](https://tectonic-typesetting.github.io).

## What needs the report texts or model calls

- `discovery/fetch_reports.py` downloads the report PDFs from arxiv.org and writes the page-numbered texts that the coders read.
- The quote check (`v2/quotes.py`) and the final origin coding (`v2/origin.py final`) need these texts.
- The model calls (`code_reports.py`, `ext64.py`, `resolve.py`, `v2/resolve.py`, `v2/origin.py A|B`, `v2/kind.py A|B`) go through thin wrappers from the author's research tool, which is not part of this release. Set `RESEARCHOS_ROOT` to provide equivalent `researchos.llm.backends` and `researchos.security.policy` modules, or replace the calls with your own client.
- The library scripts (`hf_census.py`, `modular_inheritance.py`, `core_blocks.py`, `timeline.py`) need a clone of `transformers` at the commit above.

All outputs of these steps are included, so no step is needed to check a number in the paper.
`discovery/v2/human_sample.py` draws the sample for a human check of the coding.

## Licence

Code: MIT (`LICENSE`). Data, tables, protocol and paper text: CC BY 4.0 (`LICENSE-DATA`). The quotes are short excerpts
from the cited reports, included so that each coding decision can be checked. Their copyright stays with their authors.

## Citation

```bibtex
@misc{turkoglu2026llmsexposed,
  author        = {T{\"u}rko{\u{g}}lu, Bahaeddin},
  title         = {{LLMs} Exposed: Innovation, Reproducibility, and Transparency in Technical Reports},
  year          = {2026},
  eprint        = {2611.20003},
  archivePrefix = {arXiv},
  primaryClass  = {cs.CL},
  url           = {https://arxiv.org/abs/2611.20003}
}
```
