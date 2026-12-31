# Project status

The extension under development uses **AAAIM as its sole computational annotation engine**. It adapts PathwayAnnotator’s graphical model presentation and review, acceptance, rejection and editing workflows. Standalone AAAIM remains independent. [Roadmap v1.7](ROADMAP.md) · [Approved D013](DECISIONS.md#d013-aaaim-annotation-backbone-and-pathwayannotator-gui-integration) · [Approved D014](DECISIONS.md#d014-gui-integration-architecture) · [Companion repository](https://github.com/janisshin/AAAIM-PathwayAnnotator)

## Current phase

**Phase 4A is closed. Phase 4B remains open.** Phase 4B.3 annotation provenance is submitted for independent source review and Project Maintainer approval. The GUI now distinguishes existing model annotations from AAAIM recommendations. Remaining Phase 4B work is 4B.4 local LLM integration, 4B.5 end-to-end local inference verification, and Gate 4B maintainer approval and closure. The upstream identifiers.org URI compatibility fix is separately managed. Phase 4C and later checkpoints require separate authorization. [Phase 4A closure](reports/phase_4a_report.md#phase-4a-closure) · [Phase 4B report](reports/phase_4b_report.md) · [Phase 4B.3 report](reports/phase_4b_3_report.md)

The bridge starts in saved-output review mode. Import opens a separate, unevaluated model session. An explicit species run can add reviewable results without changing the original model. Reaction inference, annotation application and export remain deferred.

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
| Phase 0R — Scope revision | Independently accepted without corrective work. [Review](reviews/phase_0r_review.md) |
| Phase 1 — Targeted GUI integration design | Independently accepted without corrective work. Gate 1 approved. [Review](reviews/phase_1_review.md) · [Report](reports/phase_1_report.md) |
| Phase 2 — AAAIM annotation interchange contract | Independently reviewed. Architecture and isolation were satisfactory. Four contract-integrity corrections were required. Gate 2 withheld. [Review](reviews/phase_2_review.md) · [Report](reports/phase_2_report.md) |
| Phase 2A — Contract integrity corrections | Independently accepted for GUI prototyping. Gate 2 approved. Complete assertion validation remained required before real annotation export. [Review](reviews/phase_2a_review.md) · [Report](reports/phase_2a_report.md) |

The former competitive benchmark, engine selection and hybrid workstream is superseded. Earlier reports, prompts, reviews, commits and branches remain historical evidence. [Prior roadmap](https://github.com/janisshin/AAAIM-PathwayAnnotator/blob/82ce6ce0228ba109251db21d6a23844ed92ef941/docs/ROADMAP.md)

## Open integration decisions

D014 approves selective PathwayAnnotator view reuse, a local Python service boundary, Python model ownership and saved-output review before live inference. Phase 3 implements the saved-output review prototype against interchange contract 1.2. Live AAAIM jobs, model annotation application and guarded saving, packaging and production service architecture remain deferred. When annotation application is implemented, progress will follow the current working model, and the GUI will distinguish applied annotations from saved annotations. [D014](DECISIONS.md#d014-gui-integration-architecture) · [Annotation progress](ROADMAP.md#save-annotated-model)
