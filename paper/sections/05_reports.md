## V. What the Reports Present as New, and Whether They Test It {#reports}

### A. What the Reports Present as New

The two coders listed {{kind.listed_A}} and {{kind.listed_B}} novelty claims of all kinds, and a claim that both listed counts twice here. The coders gave the same kind to {{kind.agree}}% of the claims (κ = {{kind.kappa|2}}). A design is the most common kind, at {{kind.pct.DESIGN}}% of all listed claims, followed by results at {{kind.pct.RESULT}}% and data or scale at {{kind.pct.DATA_SCALE}}% ({F:claims}a). Access, lower cost and new evaluations make up {{kind.pct.ACCESS}}%, {{kind.pct.EFFICIENCY}}% and {{kind.pct.EVALUATION}}%. In each coder's list alone, the shares differ from these by at most {{kind.lister_maxdiff_pooled}} points. Of the claims on which the coders agree, {{kind.six_of_agreed}}% fit one of the six kinds, and {{kind.archtrain_design.pct}}% of those about architecture or training are a design.

@@FIG claims@@

### B. Is the Part the Report's Own?

The {{all.claims}} claims about architecture or training come from {{all.reports_with_claim}} of the {{all.reports}} reports. For {{all.origin.new}} of these claims, both coders found that the part is the report's own ({F:claims}b). For {{all.origin.not_new}}, both found that the report does not present the part as its own. Mistral 7B is an example: it lists grouped-query and sliding-window attention among its main features and cites the papers that introduced them [@mistral2023]. The coders differ on the origin of the other {{all.origin.disputed}} claims.

### C. Are the Report's Own Parts Tested?

Of the {{all.origin.new}} claims about the reports' own parts, {{all.origin.new_ev.controlled.n}} ({{all.origin.new_ev.controlled.pct}}%) come with a controlled test, {{all.origin.new_ev.confounded.n}} with a confounded test and {{all.origin.new_ev.none.n}} with no test. Resampling the reports 10,000 times, so that the claims of one report stay together, gives a 95% interval of {{evidence_stats.new_ci.lo}} to {{evidence_stats.new_ci.hi}}%. However the claims of disputed origin are assigned, the share stays between {{evidence_stats.new_min.pct}} and {{evidence_stats.new_max.pct}}%. For parts that are not the report's own, it is {{all.origin.not_new_ev.controlled.pct}}% ({{all.origin.not_new_ev.controlled.n}} of {{all.origin.not_new}}, interval {{evidence_stats.not_new_ci.lo}} to {{evidence_stats.not_new_ci.hi}}%), and over all {{all.claims}} claims it is {{all.controlled.pct}}%.

Only {{evidence_stats.controlled_reports_multi|w}} of the reports with a controlled test, ELECTRA and X-MOD, also state more than one training run, and in both these are fine-tuning runs from one pre-trained model [@rep_electra; @rep_xmod]. So no report states that a controlled test was repeated over more than one pre-training run. Over all reports, {{all.multi_run.n}} of {{all.reports}} state more than one training run or a spread across runs, and only Mamba says that a result comes from a single run.

Counted by report ({F:claims}c), {{all.origin.reports_with_new}} reports present at least one part as their own. Of these, {{all.origin.reports_new_any.n}} give a controlled test for at least one such part, and {{all.origin.reports_rule1_met}} for every such part and every part whose origin the coders dispute. Of the {{all.reports_with_claim}} reports with a claim about architecture or training, {{all.rule1_all.n}} give a controlled test for every such claim.

### D. Results and Comparisons

Scores taken from other reports may come from other prompts and settings [@melis2018]. {{all.rerun.n|W}} reports reran every compared model in one evaluation setup. In {{all.copied.n}} reports, some or all of the scores come from other reports. {{all.third_party.n|W}} reports include an evaluation run by another party, such as an external leaderboard.

### E. Data and Scale

The number of training tokens is given in {{all.tokens.n}} reports and the compute in {{all.compute.n}}. {{all.data_full.n|W}} give the data mixture in full, and {{all.data_partial.n}} more give it in part, as categories or some of the sources. {{all.all_three.n|W}} reports give all three.

### F. Do the Results Depend on the Coding?

{T:robust} repeats the main results in parts of the data, on the claims that both coders listed, and for each coder alone. In every row, fewer than half of all claims and fewer than half of the claims about the reports' own parts come with a controlled test, and few reports give the data mixture, the token count and the compute together.

The two rounds of coding differ in how the claims without a controlled test divide: {{first40.none.pct}}% of the claims of the first round have no test, against {{added24.none.pct}}% in the second. Each coder alone shows this ({{subset_none.A.first}}% against {{subset_none.A.other}}% and {{subset_none.B.first}}% against {{subset_none.B.other}}%), and the first coder ran in the same way in both rounds, so the second coder's change of setup does not explain it. A permutation test that redraws the first 40 reports at random within each year gives p = {{subset_test.p|2}} for this difference and at least {{subset_test.others_min|2}} for the differences between the two rounds in the other columns of {T:robust}. The gap may come from the reports or from the coding, and the split between a confounded test and no test is less certain than the share of controlled tests.

@@TABLE robust@@
