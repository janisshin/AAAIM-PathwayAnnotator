# Decision log

Project Maintainer approved D001–D011 in the [Phase 0A.1 authorization](prompts/phase_0a_1.md#1-authorization-and-context). Identifiers remain stable across revisions.

| ID | Decision and status | Rationale and supporting evidence | Implications and reconsideration |
| --- | --- | --- | --- |
| D001 | **Approved.** The product is an optional AAAIM extension. | The extension preserves standalone AAAIM and gives the integration a defined scope. [Roadmap purpose](ROADMAP.md#1-purpose-and-scope) | Any material change to the product identity requires Project Maintainer’s explicit decision. |
| D002 | **Approved.** PathwayAnnotator’s GUI is the intended foundation for the extension. | Its curation interface is the intended basis for the user workflow. [Integration roadmap](ROADMAP.md) | Review technical and licensing feasibility. Bring a documented blocker and any proposed alternative to Project Maintainer. |
| D003 | **Historically approved. Superseded by [D013](#d013-aaaim-annotation-backbone-and-pathwayannotator-gui-integration).** Comparative evaluation precedes engine selection and default configuration. | Native utility, controlled comparison, and family generalization answer different questions. [Historical roadmap](https://github.com/janisshin/AAAIM-PathwayAnnotator/blob/82ce6ce0228ba109251db21d6a23844ed92ef941/docs/ROADMAP.md) | Under the original scope, defaults would be selected using reviewed evidence at Gate A. D013 closes competitive engine selection and its benchmark prerequisites. |
| D004 | **Historically approved. Superseded by [D013](#d013-aaaim-annotation-backbone-and-pathwayannotator-gui-integration).** Hybrid development is conditional on evidence. | Paired errors and measured user benefit determine whether added complexity is justified. [Historical roadmap](https://github.com/janisshin/AAAIM-PathwayAnnotator/blob/82ce6ce0228ba109251db21d6a23844ed92ef941/docs/ROADMAP.md) | Under the original scope, Gate A determined whether prototypes proceeded and Gate B required independent validation. D013 removes hybrid development and validation from scope. |
| D005 | **Approved.** Use the existing `janisshin/AAAIM-PathwayAnnotator` repository. | The inventory verified the existing companion checkout, origin, and remote base. [Inventory](reports/phase_0a_report.md#b-local-repositories-and-worktrees) | Put companion changes in this repository. A repository change requires separate approval. |
| D006 | **Approved in part.** Use Option B with independently pinned engines and isolated external working resources. The original multi-engine application is superseded by [D013](#d013-aaaim-annotation-backbone-and-pathwayannotator-gui-integration). | The companion can hold project code and provenance while engine checkouts and writable outputs sit outside protected repositories. [Options comparison](reports/phase_0a_report.md#f-workspace-options) | Retain repository isolation and source pinning. Pin AAAIM as the engine and PathwayAnnotator as a GUI source. Establish exact paths, toolchains, and pins after authorization. |
| D007 | **Approved.** Protect existing AAAIM research and private archives. | Scientific provenance depends on original manifests, configurations, and artifacts. [Protected artifact inventory](reports/phase_0a_report.md#d-protected-artifacts) | Preserve original custody and access controls. Any proposed modification or reuse requiring access receives separate authorization. |
| D008 | **Approved.** Use phase gates with independent browser ChatGPT review. | The authorizing reviewer needs evidence from the actual deliverables. [Workflow](WORKFLOW.md) | Publication and commit-level access support review. Project Maintainer authorizes further execution after review, including any corrective work. |
| D009 | **Approved.** Publish authorized reviewable deliverables on GitHub. | Pinned commits and independently verified remote SHAs provide an auditable record. [Publication protocol](WORKFLOW.md#publication-and-review) | Use dedicated branches. Any prompt-specific publication limits and required approvals for merging, tagging, or releasing take precedence. |
| D010 | **Approved.** Version authorized execution prompts and detailed phase reports. | The browser reviewer and later sessions need recoverable instructions and evidence. [Reporting protocol](WORKFLOW.md#reports-and-evidence) | Record blockers, scope and approval state. A read-only phase requires separate authorization for documentation publication. |
| D011 | **Approved.** Use publication-safe documentation for the currently public repository. | Private resources, personal paths, and restricted scientific details may appear in local evidence. [Publication record](reports/phase_0a_report.md#publication-record) | Publish cleared material and record omissions. Keep restricted records outside published Git. Visibility or access changes require separate approval. |

## D012 Conserve Codex usage

**Approved.** Codex usage conservation is a project-wide requirement for all subsequent phases. Reuse verified evidence, investigate only material scientific or engineering questions, inspect targeted source paths, and begin experiments at the smallest scientifically meaningful scale. Prefer consolidated reports, efficient verification and explicit deferral. Stop investigations once the next decision has sufficient evidence.

This decision preserves scientific validity, reproducibility, statistical rigor, data integrity and essential software testing. For any proposed substantial additional investigation, the Execution Agent must explain the expected decision value and obtain Project Maintainer approval before proceeding. Reconsider the scope of deferred work when a concrete decision or validity requirement depends on it. [Phase 0C execution priorities](prompts/phase_0c.md#1-objective-and-execution-priorities) · [Roadmap requirement](ROADMAP.md#22-codex-usage-conservation)

## D013 AAAIM annotation backbone and PathwayAnnotator GUI integration

**Approved by the Project Maintainer.** Develop the optional AAAIM GUI extension in the existing companion repository. AAAIM is the sole computational annotation engine. Adapt PathwayAnnotator’s graphical model presentation and human-in-the-loop review, acceptance, rejection and editing functionality. PathwayAnnotator’s native algorithms and knowledge pack are outside the annotation pipeline’s intended dependencies.

Preserve standalone AAAIM and its capabilities for chemical, protein, gene, complex and reaction annotations where supported by the selected AAAIM configuration. Keep AAAIM’s scientific results, manuscript artifacts and protected branches intact. D001, D002, D005, D007 and the independent-review and publication safeguards continue to apply. Keep D006’s isolation and source pinning under the revised roles. D012 remains permanent and future investigations must directly support the GUI integration objective.

The Project Maintainer has selected AAAIM and considers comparative engine performance unnecessary as a prerequisite for this product. Competitive benchmarking and engine selection, shared comparative evaluation, and hybrid annotation development are superseded. Phase 0C documented development-set exposure and unresolved provenance limits in PathwayAnnotator’s historical benchmark. Those findings limit interpretation of its reported performance. They leave relative engine quality and the feasibility of a scientifically valid future comparison open. Reopening the comparative or hybrid scope requires a new explicit decision from the Project Maintainer. [Phase 0R authorization](prompts/phase_0r.md#4-record-the-revised-project-direction) · [Historical benchmark findings](reports/phase_0c_report.md) · [Roadmap v1.0](ROADMAP.md)

## D014 GUI integration architecture

**Approved by the Project Maintainer** after independent Phase 1 acceptance and Gate 1 recommendation. [Phase 1 review](reviews/phase_1_review.md) · [Phase 1 report](reports/phase_1_report.md)

1. Selectively reuse PathwayAnnotator’s Rust/Leptos/WASM presentation and curation components.
2. Replace its native engine- and pack-dependent session boundary.
3. Use a same-origin local Python service for eventual frontend communication.
4. Keep AAAIM as an independently managed annotation dependency.
5. Give Python ownership of the original biological model and review decisions.
6. Preserve the original SBML bytes.
7. Keep engine recommendations separate from user-approved annotation changes.
8. Use guarded export to a new file.
9. Develop the saved-output review workflow before live inference.
10. Use the Phase 1 source pins as provisional implementation baselines.

Source pins:

- PathwayAnnotator: `f3c4448ec78f5bad22b734b076f4e37ab62bd8bd`
- AAAIM: `fdbd0ab5d23809bb59b7e0cb4b0e77323a4eec2f`

The architecture is approved. Runtime feasibility remains subject to implementation testing. No final web framework, packaging mechanism or SBML writer implementation has been approved. D012 and D013 remain in force. AAAIM remains the sole computational annotation engine.

## D015 Native local inference in AAAIM

**Approved by the Project Maintainer.** Original AAAIM owns native local LLM provider support. PathwayAnnotator will consume AAAIM’s native inference interface through the existing companion integration. This supersedes the companion-side provider workaround considered in Phase 4B.4A. Approval establishes architectural ownership. Implementation remains a separate phase. [Targeted investigation](reports/phase_4b_4a_local_inference_investigation.md#targeted-metabollm-findings)

## D016 Temporary AAAIM fork pin for native local inference

**Approved by the Project Maintainer.** Phase 4B.4B and Phase 4B.4C.1 are closed. Until upstream integration, PathwayAnnotator may pin AAAIM to the verified fork revision `f3c98fd166759996c4831a9d5b73550f1326b512` on `janisshin/AAAIM` `feature/native-local-llm-provider` and reuse the historical CUDA `aaaim` interpreter. This pin is temporary and must be revisited after upstream integration. It does not close Gate 4B or authorize Phase 4C. [4B.4C.2/4B.5 report](reports/phase_4b_4c_2_4b_5_report.md)

## Open decisions

Exact workspace paths, standalone-compatible packaging, licensing, attribution and redistribution remain open. The Project Maintainer reported PathwayAnnotator adaptation permission. Official upstream endorsement remains unverified. Runtime GUI compatibility, frontend extraction and SBML round-trip fidelity remain unverified. [Licensing inventory](audits/pathwayannotator_licensing_inventory.md) · [D014](#d014-gui-integration-architecture)
