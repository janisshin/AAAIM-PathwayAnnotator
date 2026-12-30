# Project status

The extension under development uses **AAAIM as its sole computational annotation engine**. It adapts PathwayAnnotator’s graphical model presentation and review, acceptance, rejection and editing workflows. Standalone AAAIM remains independent. [Roadmap v1.3](ROADMAP.md) · [Approved D013](DECISIONS.md#d013-aaaim-annotation-backbone-and-pathwayannotator-gui-integration) · [Approved D014](DECISIONS.md#d014-gui-integration-architecture) · [Companion repository](https://github.com/janisshin/AAAIM-PathwayAnnotator)

## Current phase

**Phase 1 is accepted and Gate 1 is approved.** D014 records the GUI integration architecture. Phase 2 received independent review; Gate 2 approval was withheld pending contract-integrity corrections. **Phase 2A is complete and awaiting independent review.** Gate 2 remains unapproved. Phase 3 remains unauthorized. [Phase 2 review](reviews/phase_2_review.md) · [Phase 2A prompt](prompts/phase_2a.md) · [Interchange contract](interchange_contract.md) · [Phase 2A report](reports/phase_2a_report.md) · [Gate 2](ROADMAP.md#phase-2--aaaim-annotation-interchange-contract)

Runtime compatibility, frontend extraction and SBML round-trip fidelity remain unverified.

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

The former competitive benchmark, engine selection and hybrid workstream is superseded. Earlier reports, prompts, reviews, commits and branches remain historical evidence. [Prior roadmap](https://github.com/janisshin/AAAIM-PathwayAnnotator/blob/82ce6ce0228ba109251db21d6a23844ed92ef941/docs/ROADMAP.md)

## Open integration decisions

D014 approves selective PathwayAnnotator view reuse, a local Python service boundary, Python model ownership and saved-output review before live inference. Phase 2A revises the interchange contract to version 1.1. Final web framework, packaging, SBML writing, frontend extraction and live AAAIM jobs remain later authorized work. Gate 2 has not been approved. [D014](DECISIONS.md#d014-gui-integration-architecture) · [Phase 2A report](reports/phase_2a_report.md)
