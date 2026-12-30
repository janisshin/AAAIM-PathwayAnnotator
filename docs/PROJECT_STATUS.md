# Project status

The project is an optional AAAIM extension incorporating PathwayAnnotator’s GUI. Comparative evaluation determines supported annotation engines and defaults. Hybrid development depends on empirical findings. The designated development repository is public. [GitHub repository](https://github.com/janisshin/AAAIM-PathwayAnnotator)

[Roadmap v0.7](ROADMAP.md) · [Approved decisions](DECISIONS.md) · [Development workflow](WORKFLOW.md)

## Current work

| Workstream and phase | Status | Records |
| --- | --- | --- |
| Workstream A, Phase 0A repository and workspace inventory | **Accepted for documentation and workspace planning, with outstanding verification items.** | [Prompt](prompts/phase_0a.md), [report](reports/phase_0a_report.md) |
| Workstream A, Phase 0A.1 documentation initialization | **Completed, published and independently accepted on 2026-12-30.** The browser verified the remote branch SHA, exact commit and document contents. | [Prompt](prompts/phase_0a_1.md), [report](reports/phase_0a_1_report.md), [independent review](reviews/phase_0a_1_review.md) |
| Workstream A, Phase 0B PathwayAnnotator source audit | **Independently accepted as a static source-code audit.** | [Prompt](prompts/phase_0b.md), [report](reports/phase_0b_report.md), [independent review](reviews/phase_0b_review.md), [source map](audits/pathwayannotator_source_map.md), [capability matrix](audits/pathwayannotator_capability_matrix.md), [licensing inventory](audits/pathwayannotator_licensing_inventory.md) |
| Workstream A, Phase 0C benchmark methodology audit | **Independently accepted without corrective work.** Historical pack membership and bytes remain unverified. Reproduction is partially established. | [Prompt](prompts/phase_0c.md), [report](reports/phase_0c_report.md), [independent review](reviews/phase_0c_review.md) |
| Workstream A, Phase 0D AAAIM evidence consolidation and comparative compatibility | **Complete, awaiting independent review.** Candidate configurations and reuse conditions are documented. | [Prompt](prompts/phase_0d.md), [report](reports/phase_0d_report.md) |
| Workstream A, Phases 0E–0F and 1–5 | Pending separate authorization | [Workstream A roadmap](ROADMAP.md) |
| Workstreams B and C, Phases 6–11 | Pending the relevant scientific and integration gates | [Master roadmap](ROADMAP.md) |

Documentation privacy updates are complete across the existing branches. The two affected phase branches received verified forward-only redactions, and main required no edit. The [Phase 0C report](reports/phase_0c_report.md#9-outstanding-questions-and-deferred-work) records the branch SHAs. New documentation uses neutral project roles and follows the approved [Codex usage conservation requirement](DECISIONS.md#d012-conserve-codex-usage).

The next proposed phase is **0E**, consolidation of the source audits and comparative assessment by the Scientific and Technical Reviewer. **Phase 0E and Phase 1 remain unauthorized.** The Project Maintainer must explicitly authorize further execution after independent review.

## Outstanding verification

| Issue | Evidence and next review |
| --- | --- |
| Historical versus reconstructed reaction corpus | Keep the historical 4,379 reactions across 68 models distinct from the reconstructed 5,816 reactions across 74 models. The correspondence remains unverified. |
| Validation and selection exposure | The 969-reaction validation partition was used for development and configuration selection. The 163-reaction pilot was sampled from validation and oversampled failure strata. These are development evidence. |
| Potential held-out data | The 1,350-reaction partition was prospectively evaluated after freeze v3, with earlier full-corpus exposure. Cross-engine membership and family independence are unresolved. Reserve independent hybrid validation data where feasible during Phase 2, before comparative outcomes are inspected. |
| Engine and resource provenance | Phase 0D records candidate AAAIM baselines and reuse limits. Baseline selection, standalone species benchmark provenance, exact historical PathwayAnnotator pack/model inputs, and cross-engine overlap remain open. |
| Protected AAAIM working states | Git ownership restrictions left staged, unstaged, and untracked states unverified. Some local tracking refs were stale relative to GitHub, and release/tag metadata was incomplete. Keep these limits in the Phase 0 audit. |
| Toolchains and environment | Rust and Cargo were absent from the inspected Windows PATH. WSL distributions, RAM, and some toolchain details remain unverified. Confirm during separately authorized environment setup. |
| Licensing and redistribution | Phase 0B records code and data declarations separately. Mixed-source pack redistribution, final companion licensing and attribution remain open. |
| Protected records | Confirm custody, authorization and provenance before reusing restricted artifacts. Phase 0D used public summaries and manifests. |

The evidence and Phase 0A acceptance limits are recorded in the [inventory report](reports/phase_0a_report.md).
