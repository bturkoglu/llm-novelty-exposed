## VIII. Limitations {#limits}

The study covers one library at one date. It leaves out closed models, the {{frame.no_arxiv}} architectures whose documentation links no arXiv paper, and releases that reuse the class of an earlier architecture, such as Llama 2 and Qwen2.5. The sample thus leans toward releases with a new architecture. Where the first linked paper was left out ({F:flow}), we did not follow later links on the page. {T:robust} also gives the results for the {{text2023.reports}} text models from 2023 on.

Language models did the coding. On some annotation tasks they match human coders, and on others they do not [@gilardi2023; @ziems2024]. A script confirmed that the quotes are in the reports, but no human has yet checked the coded values against the reports, so we do not know how many tests and disclosures the coders missed.

The origin follows what a report says. A report that presents an earlier idea as its own without citing it counts as presenting its own part, because we did not search the earlier literature, so the count of the reports' own parts may be too high.

In {{curves.n}} of the {{curves.d}} confounded claims the quote points to a figure or a curve ({S:method}-B). Counting these as controlled would raise the share of controlled tests from {{all.controlled.pct}} to {{curves.pct_if}}% over all claims, and from {{all.origin.new_ev.controlled.pct}} to {{curves.own_pct_if}}% for the reports' own parts. The protocol does not separate tests at reduced scale from tests at full scale.

The third model was developed by Google, which wrote six of the reports, and {T:robust} gives the results without them.

We do not measure the quality of any model, and an untested claim may still be true.
