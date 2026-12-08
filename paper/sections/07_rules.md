## VII. Reporting Rules for Technical Reports {#rules}

Model cards [@mitchell2019], datasheets [@gebru2021], the NeurIPS checklist [@pineau2021] and the transparency indices [@bommasani2023; @liesenfeld2024] do not ask a report what kind of novelty it claims or where each new part comes from. {T:rules} turns the evidence that {T:kinds} lists for designs, results, data and access into seven rules. The coding measures Rule 5 and the first part of Rules 1 to 4. The table counts the reports that meet each, and {F:scorecard} shows each report. {{top_list}} meet {{all.max_score|w}} of the five, no report meets more, and {{all.score_dist.0}} meet none. Rule 1 applies only to the {{all.origin.reports_with_new}} reports that present a part as their own, and the others can meet at most four.

@@TABLE rules@@

@@FIG scorecard@@

**Rule 1** applies to each claim the advice of Lipton and Steinhardt to show where a gain comes from [@lipton2018]. A controlled test costs compute, but the reports of {{all_tested_cited}}, which meet the rule, ran theirs on smaller models or on fewer training tokens than the largest model they release. When no controlled test was run, the rule asks only for a sentence saying so. **Rules 2 and 3** tell readers how much weight a difference can carry. Rules 2, 4 and 5 restate items of existing checklists [@pineau2021; @bommasani2023], and Rule 3 the advice of Melis et al. [@melis2018]. A report can meet Rule 4 at release through early outside access or a public leaderboard.

**Rules 6 and 7** are new and were not scored. Rule 6 asks a report to keep apart what it introduces and what it adopts, which the origin coding checks only for the parts named in novelty claims. Rule 7 asks it to describe the difference from the closest public model, as {F:llama} does for five models, and this was not coded.

{T:examples} applies the measured rules to Mamba, which tests the two parts it presents as its own [@mamba2023], and to Mistral 7B, which presents none as its own and reruns all compared models in one setup [@mistral2023].

@@TABLE examples@@
