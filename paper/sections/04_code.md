## IV. What the Code Shows {#code}

### A. Reuse Over Time

{F:reuse}a shows the architectures by the year they were added to the library, as given on their documentation pages. From 2020 to 2023, {{reuse.early.n}} of the {{reuse.early.d}} new architectures ({{reuse.early.pct}}%) took at least two of their three core blocks from another model. In 2024 it was {{reuse.borrow2.4}} of {{reuse.added.4}} ({{reuse.pct.4}}%), in 2025 {{reuse.borrow2.5}} of {{reuse.added.5}} ({{reuse.pct.5}}%), and in 2026 up to 13 November {{reuse.borrow2.6}} of {{reuse.added.6}} ({{reuse.pct.6}}%).

The rise coincides with a change in how the library is written. From about 2024, its developers write a new model as an edit of an older one, in what they call modular files. Our data cannot separate this change of practice from a change in how models are designed. Older architectures that were later rewritten as modular files count with their new code, among them {{reuse.early_rewritten|w}} of the {{reuse.early.n|w}} from 2020 to 2023 that take at least two blocks. Code copied without a mark counts as the architecture's own.

{F:reuse}b shows which models the blocks come from. Across the library, {{reuse.blocks_total}} core blocks are taken from another model. Llama lends {{reuse.lenders.0.1}} of them, to {{reuse.lenders.0.2}} architectures. No other model lends more than {{reuse.lenders.1.1}}.

@@FIG reuse@@

### B. Five Models Next to Llama

{F:llama} lists what five open models, chosen because they are well known, change in the library code of Llama: Qwen2 [@qwen2_2024], Qwen3 [@qwen3_2025], Mistral 7B [@mistral2023], OLMo 2 [@olmo2_2025] and Gemma [@gemma2024].

@@FIG llama@@

Most of these parts are older than the models that use them. Sliding-window attention dates from 2019 and 2020 [@child2019; @beltagy2020], GLU variants and the normalisation of queries and keys (QK-norm) from 2020 [@shazeer2020; @henry2020]. Each of the five reports cites an earlier source for its main change, though not always the earliest. The Qwen3 report writes that its authors "introduce QK-Norm (Dehghani et al., 2023) to the attention mechanism to ensure stable training" [@qwen3_2025; @dehghani2023]. The models also differ in data, training and size, which the code comparison does not show.
