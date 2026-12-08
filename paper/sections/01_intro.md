## I. Introduction {#intro}

The Hugging Face *transformers* library is a widely used code base for open models [@wolf2020]. It added {{reuse.added.5}} language-model architectures in 2025, and many of them come with a technical report that says what is new. Half of the {{all.reports}} reports studied here had more than {{venue.citations_median}} citations on Semantic Scholar on 4 December 2026.

The question we ask comes from research on metaheuristics, where Sörensen asked whether methods presented as new were in fact new [@sorensen2015] and other studies took single algorithms apart [@weyland2010; @camacho2023]. Studies of innovation add that much of what is new is a new combination of known parts [@weitzman1998; @fleming2001; @uzzi2013]. For LLMs we ask what can be new in a release, how much of a new model is taken from earlier models, and whether the report gives the evidence for what it calls new.

A model is the result of many choices: architecture, training data, size, training recipe and post-training. A new release often changes several of them at once and is then compared with earlier models, which ranks the models but cannot show which change helped ({F:idea}a). To learn what one change adds, the model has to be trained with and without it while everything else stays the same ({F:idea}b). When many published changes to the Transformer were tested in one shared code base, most did not help [@narang2021], and a repeat at 1 to 3 billion parameters found the same [@narang_update2026].

@@FIG idea@@

{S:new} sets out six kinds of novelty that an LLM release can claim and the evidence that each kind needs. We then coded the {{all.reports}} technical reports linked from the documentation of the *transformers* library: what each presents as new, whether a claimed part is the report's own, and whether the report gives the evidence ({S:method}, {S:reports}). We also compared the code of the library's {{frame.architectures}} language-model architectures ({S:code}) and propose seven reporting rules ({S:rules}).
