## III. Data and Method {#method}

### A. The Reports

We took the sample from the documentation of the *transformers* library, which describes each architecture on its own page. The first arXiv paper linked on that page counts as the report of the architecture ({F:flow}). The snapshot is commit 0d7a621 of 13 November 2026. It holds {{frame.architectures}} architectures with a class for causal language modelling whose name ends in ForCausalLM, which is how we define a language-model architecture. Older models such as GPT-2 name this class differently and are not included. The definition does include encoder-decoder models, models that generate speech, music or text from images, and some encoder models, such as ELECTRA.

Of the {{frame.architectures}} architectures, {{frame.no_arxiv}} link no arXiv paper. The other {{frame.linked}} link {{frame.papers}} different papers, because some architectures share one. A shared paper is assigned to the architecture that was added to the library first. A paper counted as a technical report if its title or abstract names the model, it dates from 2020 or later, and it describes the model rather than one component of it. This left {{frame.eligible}} reports. We coded all of them, each in the latest arXiv version on the day of download.

@@FIG flow@@

### B. What Was Coded

{T:scheme} lists the coded items. A novelty claim is a contribution that the authors state as new, novel, first or key in the abstract, the list of contributions or the introduction. Because "key" counts, a claim can concern a part that the report adopts. Each claim got a category, and for claims in the categories architecture and training the coders also recorded the evidence. The evidence of the other claims, including those on post-training and tokenizers, was not assessed claim by claim. In a later pass, each claim got one of the six kinds of {T:kinds}, or none, and each claim about architecture or training got the origin of its part. A claim that names a part and its effect got the kind of the part, and a claim that joins two kinds got the kind it names first.

The evidence has three levels. A *controlled* test compares the model with and without the claimed part at matched size, data and number of training tokens. A *confounded* test compares, but other things change as well. A comparison shown only as training curves, without a table of results, was also coded as confounded, because the coders read the text and not the figures. *None* means the report gives no comparison for the claim.

The origin follows what the report says about the part. The report may present the part as its own, as its own change to or combination of earlier parts, or as taken from earlier work, or it may not say where the part comes from. We call a part the report's *own* when both coders chose one of the first two, and not its own when both chose one of the last two.

@@TABLE scheme@@

### C. How It Was Coded and Checked

Two language models from different developers, Claude Opus 5.5 (the first coder) and GPT-6.1 Sol (the second), coded every report independently from the same page-numbered text of the whole report and the same instructions. They coded a random sample of 40 reports, stratified by year, on 14 November 2026, and the other 24 on 4 December, when the study was extended to all reports. GPT-6.1 Sol ran through a cloud service with its default settings in the first round and through its command-line tool, with high reasoning effort, in the second. For every value they had to give a word-for-word quote and its page. A script then searched the text of the stated page and its two neighbours for each quote, ignoring case, spacing, punctuation and line-end hyphens. A value whose quote was not found fell to the lowest level, and a claim whose quote was not found was dropped. This happened to {{quote_check.A.failed}} of {{quote_check.A.checked}} quotes of the first coder and {{quote_check.B.failed}} of {{quote_check.B.checked}} of the second. A value at the lowest level, such as "not reported" or "none", needs no quote, so the script cannot catch a coder who missed something in the report.

The two coders agreed on most report-level items ({T:agree}). Agreement, given as Cohen's κ, was lowest for the data mixture ({{agree.data_disclosure.kappa|2}}).

@@TABLE agree@@

Agreement on which claims a report makes was lower. The first coder listed {{flow.A_listed}} claims about architecture or training and the second {{flow.B_listed}}. A script paired claims whose words overlap with a Jaccard index of at least 0.25 and whose pages are at most two apart. It found {{flow.matched}} pairs among {{flow.distinct}} distinct claims, with κ = {{agree.C2_ablation_aligned.kappa|2}} for the evidence level of a pair. The other {{flow.single}} claims were listed by one coder only. A claim that both coders listed was kept. A third model from another developer, Gemini 4 Neon, read every disputed item together with the pages that the coders had cited and their neighbours. It settled the {{flow.matched_differ}} pairs with different levels and the disputed report-level items. For each claim listed by one coder it decided whether the report states the claim as a contribution, kept {{flow.single_kept}} and dropped {{flow.single_dropped}}, and coded the evidence of those it kept. Its quotes went through the same check. The final coding holds {{all.claims}} claims about architecture or training, and no two claims of a report reach a Jaccard index of 0.5.

The kind and the origin were added afterwards by the same two models, again without seeing each other's codes. The kind was coded from the claim text alone, for all {{kind.n}} claims in the two lists. The origin was coded from the full report, with a quote, for all {{origin_coding.items}} claims about architecture or training that either coder had listed, and the coders did not see the evidence levels. Where one coder found the part the report's own and the other did not, the claim counts as disputed and was not settled by a third model. {S:reports}-C shows how far the disputed claims could move the result.

### D. The Code

For each of the {{frame.architectures}} architectures we checked whether its three core blocks are its own or are taken from another model in the library. The blocks are the classes for attention, for the feed-forward network and for the decoder layer that joins them. An architecture without such a class, for example one without attention, has fewer blocks to take. A block counts as taken when its class inherits from another model's class in the architecture's modular file or is marked as copied from another model in its modeling file. It is credited to the model named there. This measures reuse of code, which need not match where a design idea came from. For five well-known models whose code is written as a variant of Llama, we also compared the code line by line.
