# Phase 0R — Project scope revision and Roadmap v1.0

[Authorization](../prompts/phase_0r.md) · [D013](../DECISIONS.md#d013-aaaim-annotation-backbone-and-pathwayannotator-gui-integration) · [Roadmap v1.0](../ROADMAP.md)

## Scope decision

The Project Maintainer approved an optional human-in-the-loop GUI extension for AAAIM. AAAIM supplies all computational annotation. PathwayAnnotator supplies reusable model presentation, review, acceptance, rejection and editing functionality. The annotation pipeline is designed to operate independently of PathwayAnnotator’s native algorithms and knowledge pack. Preserve standalone AAAIM and the chemical, protein, gene, complex and reaction annotations supported by the selected AAAIM configuration.

Competitive engine selection, comparative benchmarking and historical benchmark reproduction, shared comparative datasets, cross-engine exposure and family-clustering work, non-inferiority and superiority gates, complementarity and oracle-union analysis, and hybrid retrieval, cascades, routing and validation are superseded. D003 and D004 are explicitly superseded. D006 retains repository isolation and source pinning, with its original multi-engine application superseded. D012 remains a standing execution requirement.

## Retained evidence and revised plan

Phases 0A through 0D retain their accepted historical findings. Phase 0B GUI/model-editing and licensing evidence and Phase 0D AAAIM interface, configuration and regression evidence inform integration. Phase 0C remains historical benchmark evidence with its original limitations. Phase 0E was completed as a reviewer assessment in conversation and was not published. Its competitive recommendations are superseded. Phase 0F was cancelled and replaced by the integration planning and approval process. [Historical disposition](../PROJECT_STATUS.md#historical-foundation) · [Phase 0D acceptance](../reviews/phase_0d_review.md)

| Phase | Revised work |
| --- | --- |
| 0 | Retain the foundation and record scope approval. |
| 1 | Approve the GUI component reuse approach, architecture, dependencies and prototype plan. |
| 2 | Define and verify an AAAIM interchange contract. |
| 3 | Review saved outputs in a GUI prototype. |
| 4 | Connect live AAAIM and verify import, annotation, review and export. |
| 5 | Validate parity, candidate fidelity, curation, SBML integrity, failure recovery, and dependency isolation. |
| 6 | Prepare optional distribution, documentation and release for approval. |

## Changed documents

- [README](../../README.md), [roadmap](../ROADMAP.md), and [project status](../PROJECT_STATUS.md) align the active objective and gates.
- [Decisions](../DECISIONS.md) records D013 and explicit supersession. [Workflow](../WORKFLOW.md) applies the revised roles and review scope.
- [Phase 0D review](../reviews/phase_0d_review.md), [Phase 0R prompt](../prompts/phase_0r.md), and this report document approval and scope without editing the historical Phase 0D report.

The Phase 0R branch starts at the accepted Phase 0D commit `82ce6ce0228ba109251db21d6a23844ed92ef941`. Prior branch heads and main were checked before changes. The execution handoff records post-push branch verification.

## Acceptance checklist

| Criterion | Result |
| --- | --- |
| Revised product objective documented | PASS. README, project status and v1.0 agree. |
| AAAIM established as sole annotation engine | PASS. D013 and roadmap purpose. |
| PathwayAnnotator restricted to GUI and curation functionality | PASS. GUI adaptation scope excludes native inference and pack dependence. |
| D013 recorded | PASS. Approved decision with implications and scope-change gate. |
| Conflicting historical decisions explicitly superseded | PASS. D003, D004 and the multi-engine portion of D006. |
| Roadmap v1.0 established | PASS. Phases 0–6 and Gates 1–6. |
| Obsolete comparative workstreams removed | PASS. The active phases concern AAAIM GUI integration and software validation. |
| Historical evidence preserved | PASS. Earlier prompts, reports, reviews, commits and branches remain historical records. |
| Phase 0D independent acceptance recorded | PASS. [Review](../reviews/phase_0d_review.md) resolves the prior publication checks. |
| D012 preserved | PASS. Existing decision and permanent safeguard retained. |
| README and project status consistent | PASS. Optional extension under development, with Phase 1 pending authorization. |
| Repository protection maintained | PASS. Phase 0R companion documentation only. |
| Authorized documentation published | UNVERIFIED at report drafting. The handoff records push verification and file scope. |
| Remote SHA independently verified | UNVERIFIED at report drafting. The handoff records the matched SHA. |
| No unauthorized implementation or experiments performed | PASS. No implementation, dependency setup, engine inspection or scientific execution. |

## Revised Phase 1 decisions

After independent review and explicit authorization, determine the reusable GUI and curation components, remove or abstract pack-local and engine dependencies, and propose the Python-to-Rust/WASM boundary, entity presentation, model I/O reuse, licensing obligations and the smallest useful prototype. Architecture and packaging remain open. Phase 0R leaves implementation unauthorized.
