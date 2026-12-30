# Project status

The extension under development uses **AAAIM as its sole computational annotation engine**. It adapts PathwayAnnotator’s graphical model presentation and review, acceptance, rejection and editing workflows. Standalone AAAIM remains independent. [Roadmap v1.0](ROADMAP.md) · [Approved D013](DECISIONS.md#d013-aaaim-annotation-backbone-and-pathwayannotator-gui-integration) · [Companion repository](https://github.com/janisshin/AAAIM-PathwayAnnotator)

## Current phase

**Phase 0R is complete and awaiting independent review.** The Project Maintainer approved D013. Roadmap v1.0 supersedes the comparative-workstream roadmap and establishes the revised integration phases. No implementation phase has been authorized. The next proposed execution phase is **revised Phase 1 — Targeted GUI integration design**, subject to independent Phase 0R review and explicit authorization. [Phase 0R prompt](prompts/phase_0r.md) · [Phase 0R report](reports/phase_0r_report.md) · [Revised Phase 1](ROADMAP.md#phase-1--targeted-gui-integration-design)

## Historical foundation

| Historical phase | Revised disposition |
| --- | --- |
| Phase 0A — Repository inventory | Accepted for documentation and workspace planning, with verification limits recorded. Reusable foundation. [Report](reports/phase_0a_report.md) |
| Phase 0A.1 — Documentation initialization | Accepted. Versioned prompts, reports and review process remain in use. [Review](reviews/phase_0a_1_review.md) |
| Phase 0B — PathwayAnnotator architecture audit | Accepted. GUI, edit/export and license findings remain relevant. [Audit](reports/phase_0b_report.md) · [Review](reviews/phase_0b_review.md) |
| Phase 0C — PathwayAnnotator benchmark audit | Accepted historical scientific investigation. [Audit](reports/phase_0c_report.md) · [Review](reviews/phase_0c_review.md) |
| Phase 0D — AAAIM evidence consolidation | Independently accepted without corrective work. Reuse AAAIM interface, configuration and regression evidence as appropriate. [Report](reports/phase_0d_report.md) · [Review](reviews/phase_0d_review.md) |
| Phase 0E — Consolidated comparative assessment | The Scientific and Technical Reviewer completed the assessment in conversation. No Phase 0E report was published to GitHub. Comparative recommendations are superseded; the revised roadmap carries forward relevant integration conclusions. |
| Phase 0F — Comparative protocol approval | Cancelled and replaced by the integration design and gates in Roadmap v1.0. |
| Phase 0R — Scope revision | Current documentation task. Awaiting independent review. |

The former competitive benchmark, engine selection and hybrid workstream is superseded. Earlier reports, prompts, reviews, commits and branches remain historical evidence. [Prior roadmap](https://github.com/janisshin/AAAIM-PathwayAnnotator/blob/82ce6ce0228ba109251db21d6a23844ed92ef941/docs/ROADMAP.md)

## Open integration decisions

Revised Phase 1 will assess component reuse, the engine/pack dependencies to remove or abstract, the Python-to-Rust/WASM boundary, support for AAAIM’s entity types, model I/O and the applicability of code licenses and notices. Architecture, workspace details, prototype scope, final distribution and packaging are open. Reuse authorized evidence and minimize new work under [D012](DECISIONS.md#d012-conserve-codex-usage).
