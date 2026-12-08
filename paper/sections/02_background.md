## II. What Can Be New in an LLM Release {#new}

### A. Six Kinds of Novelty and Their Evidence

{T:kinds} lists six kinds of novelty that a release can claim and the evidence that shows each. We set the kinds from the claims that the coders had listed, before the kinds were coded. They are close to the types of contribution found in NLP papers, such as new methods, datasets, tasks and knowledge [@pramanick2025], with lower cost and access added for releases. A new design and the lower cost it brings need separate evidence.

@@TABLE kinds@@

A design is new if the report introduces a part, changes an earlier one or combines earlier ones in a new way. The evidence is a controlled test ({F:idea}b), repeated over more than one training run, because results vary between runs that differ only in the random seed, in pre-training as well as in fine-tuning [@sellam2021; @dodge2019; @bouthillier2021]. The Transformer paper varied its own parts to see what each one added [@vaswani2017].

A part taken from earlier work is not new, and the report should name its source. The Llama report of 2023 is an example [@touvron2023]. It named an earlier paper for each part of its architecture and presented no new method. Its main contribution was access to capable models trained only on public data.

### B. Related Studies

Of the seven related lines of work in {T:related}, two are closest: the shared-implementation tests [@narang2021; @narang_update2026] and the transparency and openness indices, which score what developers disclose about data, compute and evaluation [@bommasani2023; @liesenfeld2023; @liesenfeld2024; @white2024]. Our disclosure items overlap with the indices. None of the seven lines checks whether each claim of novelty in a report comes with a test.

@@TABLE related@@
