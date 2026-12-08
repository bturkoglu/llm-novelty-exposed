# Step 3 protocol: novelty-claim coding of release reports (frozen 2026-11-14, before any report was read)

## Sampling frame
- The 171 causal-LM architectures in `discovery/timeline.json` (HF transformers commit 0d7a621, 2026-11-13).
- Report for each architecture = the FIRST arXiv identifier linked in its `docs/source/en/model_doc/<model>.md`
  (huggingface.co/papers/<id> or arxiv.org/abs|pdf/<id>). The library documentation, not us, names the report.
- Eligible: an arXiv id exists; the arXiv title or abstract names the model or its family (metadata check only,
  done before reading the body); report dated 2020-01-01 or later. One report per arXiv id (architectures that
  share a report, e.g. dense and MoE variants, count once; the earliest-added architecture keeps it).
- Not eligible and recorded: no arXiv link (vendor blog only), link is to a component paper (e.g. RoPE) rather
  than the release report, withdrawn paper.

## Sample
- Target n = 40. Stratified by year the report appeared on arXiv: 2020-2022, 2023, 2024, 2025, 2026.
- Allocation proportional to eligible counts per stratum, minimum 4 per stratum (or all if fewer).
- Within stratum: sort eligible arXiv ids, draw with `random.Random(20261114).sample`.
- No replacement after seeing content. A drawn report that turns out ineligible on reading (e.g. not a model
  release) is recorded as such and replaced by the next draw from the same stratum seed sequence.

## Licence gate (CLAUDE.md)
- Full text only from arXiv (the reports are arXiv preprints). Licence read from arXiv OAI-PMH (`arXiv` metadata
  format). arXiv-hosted texts are OPEN under `researchos/security/policy.py::classify_license`; CC licences recorded.
- Any report whose licence cannot be read is coded locally (rule-based counts only), not sent to a model.

## Coding scheme (per report)
- C1 Claimed novelties: each contribution stated in the abstract or the contribution list/introduction, verbatim
  quote + page. Category: ARCH (layer/attention/norm/position/MoE design), DATA, SCALE, TRAIN (optimizer, schedule,
  stability), POST (SFT/RL/preference), TOK (tokenizer), CTX (long context), EFF (inference/infra), EVAL, OTHER.
- C2 Ablation, per ARCH/TRAIN claim: YES = controlled comparison with vs without at matched other settings;
  PARTIAL = comparison exists but confounded (different size/data/tokens) or only loss curves without a table;
  NO = none.
- C3 Seeds: number of independent training runs/seeds stated for any ablation or main result
  (NR = not reported, 1, >=2, or variance/CI reported).
- C4 Baselines: COMPARATORS = models in the main results table; RERUN = authors re-evaluated comparators under the
  same harness (YES/NO/MIXED/NR); SCORES_COPIED = scores taken from other reports (YES/NO/MIXED/NR);
  THIRD_PARTY = any independent evaluation (leaderboard run by others, external harness) reported (YES/NO).
- C5 Disclosure: training-data composition (FULL/PARTIAL/NONE), token count (Y/N), compute (Y/N).
- C6 New names for existing components: verbatim quote where a known technique is given a new name.
- Every coded value with a verbatim quote and page; quotes verified deterministically against the PDF text.
  A value without a verified quote is set to NR.

## Coders and agreement
- Coder A: Claude (claude CLI, no tools), coder B: Codex (subscription), independent, same prompt, same text.
- Agreement: Cohen's kappa per field on C2, C3, C4.RERUN, C5; disagreements resolved by a third pass that sees
  both codings and the quotes; the resolution rule is "the value supported by the verified quote".
- Model output is a proposal; the quote check is the authority (invariant 4).

## What would falsify the thesis
- Majority of ARCH claims with YES ablations and >=2 seeds, and majority of reports re-running comparators under
  a shared harness. Reported as is, whatever the result.

## AMENDMENT-1 (2026-12-04): all 64 eligible reports, quote check v2, third model
Written after the 24 added reports were coded and before the third pass was complete. The frame, the eligibility
rules, the coding scheme and the coder prompt are unchanged. The outputs of the first version are frozen in
`discovery/v1_sample40/`.
- Scope: all 64 eligible reports are coded (the 40 sampled reports plus the 24 of the replacement queue in
  `discovery/sample.json`). Script: `discovery/ext64.py`.
- Coder A: unchanged (Claude Opus 5.5, `claude` CLI, agent `novelty-coder`). Coder B: same model as before
  (GPT-6.1 Sol); the 24 added reports went through the Codex CLI on a subscription (`model_reasoning_effort=high`)
  because the Bedrock route is no longer used.
- Quote check v2 (`discovery/v2/quotes.py`): the first check searched `pdftotext -layout` text only. On two-column
  pages that text interleaves the columns, so quotes that are in the report were not found and their values fell to
  the lowest level (seen for OLMo, Zamba, TrOCR, BioGPT). v2 searches the layout text and the reading-order text of
  the stated page and its two neighbours. It is applied to all 64 reports, so values of the first 40 differ from the
  first version where a quote had been missed (for OLMo: runs NR -> MULTI, rerun NR -> YES, data NONE -> FULL,
  tokens N -> Y). Coder A: 766 quotes checked, 7 not found, 38 found only in reading order. Coder B: 798, 10, 30.
- Third pass (`discovery/v2/resolve.py`): the first version used xAI Grok 4.7 through Bedrock. That route is closed
  and there is no other access to the model, so Google Gemini 4 Neon (`agy` CLI, xhigh) reads the disputed items of
  all 56 reports with a disagreement, under the same prompt, rule and quote check. Six of the 64 reports come from
  Google; results are also reported without them and for each coder alone. Where both third models saw the same
  item, their decisions are compared (`discovery/v2/resolver_compare.py`).
- State on 2026-12-04: 34 of the 56 reports are resolved. The weekly Gemini quota ran out; it resets on
  2026-12-08 11:12 UTC. Until then `final_verified.json` is PROVISIONAL: the 22 pending reports carry the lower of
  the two coders' values for a disputed field, the lower level for a claim both coders list, and no claim that only
  one coder lists (`pending: true`). The built PDF carries a DRAFT header while any report is pending.
  `v12/finish.sh` runs the remaining third pass and rebuilds.
- Added, deterministic: peer-reviewed venue on record (Semantic Scholar venue, arXiv comment, or a title match in
  OpenAlex or Crossref; `discovery/v2/venues.py`, `venues_extra.py`) and citation counts (Semantic Scholar,
  2026-12-04, a proxy; `report_meta64.py`). DBLP answers automated requests with a bot check and is not used.
- Added, deterministic: for each report, the number of core blocks its architecture takes from another model
  (`timeline.json`), set against its architecture claims (`reuse_x_claims` in `v2/numbers.json`).
- Robustness subsets fixed here, before the third pass is complete: the 40 reports coded first, the other 24, the
  reports without the six from Google, each coder alone, and text models from 2023 on (reports from 2023 on without
  seven reports on models for speech, music or images, named in `v2/summarize.py`).
- Not changed although a review asked for it: no consistency rule between "rerun" and "scores copied" (each keeps
  its own quote), and no recoding of training-curve evidence. Both are stated as limits in the paper.
- Human check: `discovery/v2/human_sample.py` draws 30 claims, 20 report-level values and all renaming passages
  with a fixed seed once the coding is final; the author fills in the sheet. Not done yet.

## AMENDMENT-2 (2026-12-08, written before any origin code was produced): what the reports call new

Reason: the paper asks whether reports test "what they call new", but C1 lists every contribution a report states
as new, novel, first or key. A part the report itself credits to earlier work (Mistral 7B: GQA and sliding-window
attention with citations) is then counted as a novelty claim. The new variable separates the two.

- Items: every candidate claim about architecture or training (ARCH, TRAIN): the 81 pairs both coders list, the 49
  claims only coder A lists and the 36 only coder B lists (166 items in 55 reports, `v2/origin_items.json`). Items
  not in the final claim set are coded too and ignored in the analysis, so the code does not depend on the
  pending third pass. The item text is coder A's wording for a pair and the listing coder's wording otherwise.
- Variable ORIGIN, as the report presents the claimed part (agent `.claude/agents/origin-coder.md`):
  OWN (introduced in this report, no source named for the part), ADAPTED (the authors' own change to or combination
  of earlier parts, the earlier part named), ADOPTED (taken from earlier work: a source cited, "following" another
  model, or called standard or known), UNSTATED (neither). Quote and page required except for UNSTATED.
- Coders: coder A = Claude Opus 5.5 (`claude -p`), coder B = GPT-6.1 Sol (`codex exec`, reasoning effort high),
  each with the full page-numbered report and the item list, blind to the evidence level and to each other.
- Quote check v2 as for all other values; a code whose quote is not found becomes UNSTATED.
- Final value, by rule and without a third model: CALLED NEW if both coders code OWN or ADAPTED; NOT CALLED NEW if
  both code ADOPTED or UNSTATED; DISPUTED otherwise. Agreement: Cohen's kappa on the four levels and on the two
  groups.
- Primary result: among final ARCH/TRAIN claims that are CALLED NEW, the share with a controlled test (C2 = YES).
  Secondary: the same share for NOT CALLED NEW claims; the number of DISPUTED claims. Robustness: each coder's
  origin codes alone (rows in the robustness table).
- Descriptive, from the existing claim lists of both coders (no new coding): what the reports present as new, by
  kind: design (ARCH, TRAIN, POST, TOK, CTX), data and scale (DATA, SCALE), efficiency (EFF), evaluation (EVAL),
  other (OTHER).
- Conceptual, not coded: a table of the kinds of novelty an LLM release can claim and the evidence each needs,
  linked to the reporting rules.

### AMENDMENT-2b (2026-12-08, before any kind code was produced): kinds of novelty claim

Replaces the "descriptive, no new coding" line above. The ten topic categories of C1 do not separate a result or a
release from other claims (both sit in OTHER), so the kind of each listed claim is coded.
- Items: every claim either coder listed that passed the quote check, of all categories (428 from coder A, 453
  from coder B, 881 items, `v2/kind_items.json`), as the claim text only, without category, report or evidence level.
- Variable KIND (agent `.claude/agents/kind-coder.md`): DESIGN (a part of the architecture or of the training
  method, including post-training, tokenizer and long-context methods), DATA_SCALE (training data, model size,
  token count, context length), EFFICIENCY (lower cost of training or inference), EVALUATION (a new benchmark or
  evaluation method), RESULT (a score, a comparison, an ability or an empirical finding), ACCESS (release of
  weights, data, code or tools, or a licence), OTHER.
- Coders as for ORIGIN (Claude Opus 5.5 and GPT-6.1 Sol), blind to each other. Final value: the shared code where
  they agree, DISPUTED otherwise. Agreement: Cohen's kappa.
- Reported: the share of each kind among the 881 listed claims, and the share that fits none of the six kinds.
- Scorecard and Rule 1 (fixed 2026-12-08, before the origin results were read): Rule 1 speaks of "each part
  presented as new", so its measured part becomes "every design claim CALLED NEW has a controlled test"; a report
  with no such claim gets a dash. DISPUTED claims do not count for or against. The old measure (every ARCH/TRAIN
  claim) is reported next to it in the text (Section V-C).
