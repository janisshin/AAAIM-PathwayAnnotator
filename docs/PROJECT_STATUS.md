# Project status

The project is an optional AAAIM extension incorporating PathwayAnnotator’s GUI. Comparative evaluation determines supported annotation engines and defaults. Hybrid development depends on empirical findings. The designated development repository is public. [GitHub repository](https://github.com/janisshin/AAAIM-PathwayAnnotator)

[Roadmap v0.5](ROADMAP.md) · [Approved decisions](DECISIONS.md) · [Development workflow](WORKFLOW.md)

## Current work

| Workstream and phase | Status | Records |
| --- | --- | --- |
| Workstream A, Phase 0A repository and workspace inventory | **Accepted for documentation and workspace planning, with outstanding verification items.** | [Prompt](prompts/phase_0a.md), [report](reports/phase_0a_report.md) |
| Workstream A, Phase 0A.1 documentation initialization | **Completed, published and independently accepted on 2026-12-30.** The browser verified the remote branch SHA, exact commit and document contents. | [Prompt](prompts/phase_0a_1.md), [report](reports/phase_0a_1_report.md), [independent review](reviews/phase_0a_1_review.md) |
| Workstream A, Phase 0B PathwayAnnotator source audit | **Awaiting independent review.** Project Maintainer authorized execution through the Phase 0B prompt. | [Prompt](prompts/phase_0b.md), [report](reports/phase_0b_report.md), [source map](audits/pathwayannotator_source_map.md), [capability matrix](audits/pathwayannotator_capability_matrix.md), [licensing inventory](audits/pathwayannotator_licensing_inventory.md) |
| Workstream A, Phases 0C–0F and 1–5 | Pending separate authorization | [Workstream A roadmap](ROADMAP.md) |
| Workstreams B and C, Phases 6–11 | Pending the relevant scientific and integration gates | [Master roadmap](ROADMAP.md) |

The reviewed Phase 0A.1 commit is [a160fd52f3067bf56bca78e93d14846746e08109](https://github.com/janisshin/AAAIM-PathwayAnnotator/commit/a160fd52f3067bf56bca78e93d14846746e08109). Current authorization covers the static Phase 0B audit and publication on `phase/0b-pathwayannotator-audit`. The next proposed phase is **0C**, the PathwayAnnotator benchmark and knowledge-base exposure audit. **Phase 0C and subsequent phases are unauthorized.** Project Maintainer must explicitly authorize further execution after independent review.

## Outstanding verification

| Issue | Evidence and next review |
| --- | --- |
| Historical versus reconstructed reaction corpus | Investigate how the historical 4,379 reactions across 68 models relate to the reconstructed 5,816 reactions across 74 models. Trace manifests, eligibility, counts, and source versions in Phase 0D. |
| Validation and selection exposure | The 969-reaction validation partition was used for development and configuration selection. The 163-reaction pilot was sampled from validation and oversampled failure strata. Phase 0D should trace both as development data. Neither is an untouched independent test set. |
| Potential held-out data | The 1,350-reaction partition is a potential evaluation resource pending lineage, independence, and leakage checks in Phases 0C and 0D. Reserve independent hybrid validation data where feasible during Phase 2, before comparative outcomes are inspected. |
| Engine and resource provenance | Identify candidate AAAIM baselines and verify their exact resources and exposure in Phase 0D. Audit PathwayAnnotator’s knowledge-pack inputs, exclusions, and possible exposure in Phases 0B and 0C. Baseline selection remains open. |
| Protected AAAIM working states | Git ownership restrictions left staged, unstaged, and untracked states unverified. Some local tracking refs were stale relative to GitHub, and release/tag metadata was incomplete. Keep these limits in the Phase 0 audit. |
| Toolchains and environment | Rust and Cargo were absent from the inspected Windows PATH. WSL distributions, RAM, and some toolchain details remain unverified. Confirm during separately authorized environment setup. |
| Licensing and redistribution | Review PathwayAnnotator code licensing and each data source’s redistribution terms separately in Phase 0B. The companion’s final license and attribution arrangements remain open. |
| Protected records | Phase 0D should confirm artifact lineage and reuse authorization through the protected source inventories. Local locations and uncleared branch details were omitted from the public report. |

The evidence and Phase 0A acceptance limits are recorded in the [inventory report](reports/phase_0a_report.md).
