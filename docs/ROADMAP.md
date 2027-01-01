# AAAIM-PathwayAnnotator roadmap

**Version 1.7 · 2026-12-31**

The Project Maintainer approved the scope in [D013](DECISIONS.md#d013-aaaim-annotation-backbone-and-pathwayannotator-gui-integration), architecture in [D014](DECISIONS.md#d014-gui-integration-architecture), and native local inference ownership in [D015](DECISIONS.md#d015-native-local-inference-in-aaaim). Gates 1–3, Phase 4A, Phase 4B.3, Phase 4B.4A, Phase 4B.4B and Phase 4B.4C.1 are closed. Phase 4B remains open pending review of the temporary fork pin and end-to-end local verification. [Project status](PROJECT_STATUS.md) · [4B.4C.2/4B.5 report](reports/phase_4b_4c_2_4b_5_report.md)

## 1. Purpose and scope

Develop an optional AAAIM extension for human-in-the-loop annotation of biological models. **AAAIM is the sole computational annotation backbone.** Adapt PathwayAnnotator’s graphical model presentation and curation workflow for inspecting candidates, accepting or rejecting recommendations, making manual edits, and exporting the reviewed model. The pipeline will operate without PathwayAnnotator’s native annotation algorithms and knowledge pack.

Keep standalone AAAIM usable independently of GUI dependencies. Preserve the chemical, protein, gene, complex and reaction capabilities of the selected AAAIM configuration. The integration must faithfully represent those outputs and preserve the biological and mathematical semantics of input models.

Develop in the [existing companion repository](https://github.com/janisshin/AAAIM-PathwayAnnotator). Reuse the [approved workspace isolation](DECISIONS.md), [pinned GUI source and architecture findings](reports/phase_0b_report.md), [licensing inventory](audits/pathwayannotator_licensing_inventory.md), and [AAAIM interfaces, configurations and regression evidence](reports/phase_0d_report.md). Treat those source pins as evidence snapshots. Select implementation pins and distribution arrangements in their authorized phases.

## 2. Permanent safeguards

Use the roles Project Maintainer, Scientific and Technical Reviewer, and Execution Agent. The Project Maintainer authorizes each phase. The Scientific and Technical Reviewer independently reviews its published evidence. Approval at a gate and authorization to begin the next phase are separate recorded steps. [Development workflow](WORKFLOW.md)

### 2.1 Repository, publication and scientific integrity

- Use isolated companion work and preserve existing AAAIM manuscript and benchmark artifacts, private archives, protected branches and worktrees. Changes to either upstream project require separate authorization.
- Publish authorized prompts, reports and other deliverables on dedicated GitHub branches. Verify the full remote SHA and provide commit-pinned review links. Merges, tags and releases require explicit approval.
- Establish explicit AAAIM source, model, reference-resource and selection-policy identities. Keep scientific method changes distinct from software integration changes, and obtain separate authorization for method changes.
- Preserve evidence, provenance and uncertainty. User edits must preserve model semantics and remain distinguishable from engine predictions. Keep protected data, credentials, weights and caches outside published Git.

### 2.2 Codex usage conservation

[D012](DECISIONS.md#d012-conserve-codex-usage) remains a permanent requirement. Reuse accepted evidence, target relevant source paths, prototype at the smallest useful scale, and avoid redundant documents, checks and inference. Investigate only what informs the current decision. Defer nonessential work and stop once the evidence is sufficient. The Execution Agent must explain the expected value and obtain Project Maintainer approval before substantial additional investigations. Maintain scientific validity, reproducibility, statistical rigor, data integrity and essential software testing.

## 3. Active phases and gates

### Phase 0 — Project foundation and scope revision

Preserve the accepted investigations, repository organization, source pins, GUI and model-editing findings, licensing evidence, and AAAIM configuration and regression records. Record D013 and the [disposition of historical phases](PROJECT_STATUS.md#historical-foundation). The Project Maintainer has selected AAAIM for the extension. Comparative research is closed under the revised scope.

### Phase 1 — Targeted GUI integration design

Reuse Phase 0B to identify reusable GUI components and the seams where the existing interface assumes a native engine, pack-local identifiers, or a knowledge pack. Evaluate ways to replace or abstract those dependencies and represent AAAIM’s broader entity types. Examine the boundary between Python-based AAAIM and the Rust/WASM frontend. Assess which import, model editing and export components to retain. Confirm licensing and attribution for the proposed reuse.

Compare implementation approaches on integration feasibility, maintenance and effort. Adapt the useful components at the scope the design requires.

**Deliverables** — GUI component reuse map, integration architecture recommendation, dependency and licensing assessment, and minimal prototype implementation plan.

**Gate 1** — Approved. The Project Maintainer approved the architecture recorded in [D014](DECISIONS.md#d014-gui-integration-architecture). [Phase 1 review](reviews/phase_1_review.md)

### Phase 2 — AAAIM annotation interchange contract

Start with AAAIM’s public interfaces and reuse existing output structures where practical. Define a versioned contract covering these fields where the selected AAAIM configuration supplies them.

- Stable model-element identifiers, species and reaction distinctions, entity classifications, and existing model annotations.
- Candidate namespaces and accessions, descriptions, ranks and scores, selected recommendations, evidence and provenance.
- Abstention, exclusion, technical failure and user review or acceptance state.

Represent retrieval scores, model confidence and calibrated probabilities separately. Keep missing confidence absent. The GUI must represent AAAIM candidates independently of the PathwayAnnotator pack. Use cleared AAAIM outputs and small synthetic fixtures.

**Deliverables** — Versioned specification, minimal adapter implementation, representative fixtures, and automated contract tests.

**Gate 2** — Approved. Independent Phase 2 review withheld Gate 2 pending four contract-integrity corrections. Phase 2A completed those corrections and was accepted for GUI prototyping. [Phase 2 review](reviews/phase_2_review.md) · [Phase 2A review](reviews/phase_2a_review.md) · [Contract](interchange_contract.md) · [Phase 2A report](reports/phase_2a_report.md)

### Phase 3 — GUI review prototype

Use saved AAAIM outputs or cleared fixtures to build the smallest useful PathwayAnnotator-derived review workflow. Support navigation, species and reaction inspection, entity types, recommendations and alternatives, evidence and provenance, and accept, reject, edit and review-state controls. Represent protein, gene and complex annotations independently of the original metabolic knowledge representation.

**Deliverable** — A working review prototype that operates on saved outputs independently of live inference.

**Gate 3** — Closed following Project Maintainer manual approval and independent source-level review of the corrective checkpoint. [Gate 3 closure](reports/phase_3_revision_report.md#12-gate-3-closure)

### Phase 4 — Live AAAIM integration

Approved implementation sequence:

- **Phase 4A — Model import and session management.** Closed following manual approval and independent source review. [Closure](reports/phase_4a_report.md#phase-4a-closure)
- **Phase 4B — Live species annotation.** Open. Isolated offline pin interoperability is accepted for continued Phase 4B work. [Report](reports/phase_4b_report.md)
  - **4B.3 — Annotation provenance.** Closed after independent source review and maintainer approval. [Closure](reports/phase_4b_3_report.md#phase-4b3-closure)
  - **4B.4A — Local LLM inference investigation.** Closed. [Closure](reports/phase_4b_4a_local_inference_investigation.md#phase-4b4a-closure)
  - **4B.4B — Native AAAIM local inference and real-model verification.** Closed after maintainer approval of the verified fork revision. [AAAIM report](https://github.com/janisshin/AAAIM/blob/f3c98fd166759996c4831a9d5b73550f1326b512/docs/phase_4b_4b_real_model_verification.md)
  - **4B.4C — Companion integration.** **4B.4C.1** is closed. **4B.4C.2** temporarily pins the verified fork revision and enables native local execution. [4B.4C.1 report](reports/phase_4b_4c_1_report.md) · [4B.4C.2/4B.5 report](reports/phase_4b_4c_2_4b_5_report.md)
  - **4B.5 — End-to-end local inference verification.** Submitted with 4B.4C.2 for independent review and maintainer GUI acceptance. [Report](reports/phase_4b_4c_2_4b_5_report.md)
  - **Gate 4B — Maintainer approval and closure.** Pending.
  - Upstream identifiers.org URI compatibility remains separately managed in the original AAAIM repository.
- **Phase 4C — Working-model annotation application, manual editing, and undo/redo.**
- **Phase 4D — Live reaction annotation and reviewed species evidence handoff.**
- **Phase 4E — Safe annotated-model export.**
- **Phase 4F — Compartments and Model tabs.**

Online database search is a future curation milestone. Bulk high-confidence acceptance requires an independently approved AAAIM confidence policy.

Connect the prototype to AAAIM. Support model import, species and reaction annotation, configuration and provider selection, progress and cancellation, error reporting and recovery, review and acceptance, and annotated-model export. Define how accepted or corrected species identities are supplied to the downstream reaction workflow.

Keep review state distinct from engine predictions. Reuse valid intermediate results when inputs and configuration match. Make external provider data transmission explicit and handle credentials securely. Preserve AAAIM’s existing scientific annotation behavior and use the integration layer for orchestration.

**Deliverable** — An end-to-end AAAIM GUI extension.

**Gate 4** — Verify import, annotation, review and export together.

### Phase 5 — Integration validation and regression testing

Validate software behavior using existing cleared AAAIM case studies, fixtures and saved results. Use May–Sershen and Cook–Antotate where suitable. Add small targeted fixtures only when an important behavior lacks coverage.

| Validation area | Required evidence |
| --- | --- |
| Annotation parity | Equivalent standalone and GUI-integrated inputs and configurations produce equivalent results, accounting for documented stochastic behavior. |
| Candidate fidelity | Identifiers, ranks, evidence and provenance appear correctly. |
| Review correctness | Acceptance, rejection and editing produce the intended changes and status. |
| Annotation progress | Regression and integration tests verify that applying, removing or undoing annotations updates the overview bars, list indicators, filters and Details from the working model, and that the UI distinguishes applied changes from changes saved to disk. |
| Entity coverage | Supported chemicals, proteins, genes, complexes and reactions are represented correctly. |
| Existing annotations | Preexisting annotations survive unless explicitly edited. |
| SBML fidelity | Mathematics, biological semantics, identifiers, compartments, reaction definitions and supported metadata survive round-trip. |
| Export safety | Export writes only authorized annotation changes. |
| Failure recovery | Interrupted or failed jobs preserve models and review state. |
| Dependency isolation | Standalone AAAIM works without GUI dependencies. |
| Basic usability | The annotation review workflow is understandable and functional. |

**Deliverables** — Automated integration/regression tests, validation results, known limitations, and a release-readiness assessment.

**Gate 5** — Approve software correctness and model preservation before release preparation.

### Phase 6 — Packaging, documentation and release

Choose an optional distribution and launch mechanism that follows the approved architecture, minimizes dependencies, and preserves standalone AAAIM installation and execution. Illustrative product goals are `pip install "aaaim[gui]"` and `aaaim studio`. The packaging mechanism and commands require future decisions.

Address platforms, local and external model configuration, installation, dependencies, troubleshooting, licensing and attribution, distribution permissions, version compatibility, and release procedures. The intended architecture runs without PathwayAnnotator knowledge-pack resources. Any proposal to redistribute such resources requires independent justification and authorization.

**Deliverables** — Installable optional extension, user and developer documentation, release artifacts, and compatibility and licensing records.

**Gate 6** — The Project Maintainer must approve merging, tagging, publishing or releasing the extension.

## 4. Deferred completed-application features

These original PathwayAnnotator features are desired for the completed AAAIM-PathwayAnnotator application. They are deferred beyond the current Phase 3 revision cycle. Current exclusion is not a permanent design decision. BioModels integration, pack-dependent functionality and analytics remain outside the currently approved scope.

### Online database search

- **Intended functionality.** Allow users to search relevant external annotation databases during manual curation.
- **Dependencies and prerequisites.** Live network access, explicit user-initiated search, database selection, and a policy for which AAAIM entity types may be searched.
- **Implementation milestone.** Future curation, after separate authorization.
- **Contract or architectural changes.** Search results must enter the review workflow without mutating engine recommendations. Provenance must record that a term came from user search rather than AAAIM.
- **Outstanding decisions.** Which databases and namespaces are in scope; whether search is limited to identifiers.org-supported resources; how search hits become reviewable proposals.

### Open model

- **Intended functionality.** Support opening biological model files through the GUI.
- **Dependencies and prerequisites.** Python model ownership from D014, libSBML validation, and a snapshot of model identity, compartments, species, reactions and existing annotations.
- **Implementation phase.** Phase 4A supports local SBML. Antimony import requires later authorization.
- **Contract or architectural changes.** Replace fixture snapshots with model-derived snapshots. Preserve SBML SId identity. Do not treat list position as identity.
- **Outstanding decisions.** Supported model formats; handling of invalid or unsupported SBML; whether opening a model immediately starts AAAIM.

### Save annotated model

- **Intended functionality.** Support saving and exporting reviewed annotations to SBML.
- **Dependencies and prerequisites.** Model mutation, complete assertion validation, and a rule for applying accepted review decisions separately from engine recommendations.
- **Implementation phase.** Phase 4E.
- **Contract or architectural changes.** Export must write only authorized annotation changes and keep review state distinguishable from engine predictions.
- **Outstanding decisions.** How rejected or restored candidates affect the export workflow, and how to implement MIRIAM/SBML annotation writing.

**Annotation progress must reflect user-approved annotations.** Once model annotation application is supported:

- Accepting a recommendation should apply the approved change to the working model and visibly advance annotation progress when it identifies an element.
- Successfully applying a manual annotation updates identification counts from the working model. Removing or undoing an annotation recomputes those counts from the remaining annotations.
- The overview bars, list status indicators, filters and Details panel stay synchronized with the current working model state.
- The GUI distinguishes annotations applied to the working model from annotations saved to disk. A failed save must leave applied changes visibly unsaved.
- Add regression and integration tests for this behavior when annotation application and saving are implemented.

Phase 3 acceptance records a review decision and leaves the Identified count unchanged. It remains the expected saved-output prototype behavior.

### Undo/Redo

- **Intended functionality.** Support reversal and restoration of user annotation-editing actions.
- **Dependencies and prerequisites.** A session history of review or model-edit actions. Original PathwayAnnotator undo operates on model edits.
- **Implementation phase.** Phase 4C.
- **Contract or architectural changes.** Review history must remain reconstructable. Undo must not rewrite engine results.
- **Outstanding decisions.** Whether undo applies to review decisions only, or also to later SBML mutations.

### Compartments tab

- **Intended functionality.** Support inspection and manual curation of compartment annotations.
- **Dependencies and prerequisites.** Compartment identity in the snapshot or model, existing GO or other compartment annotations, and manual edit controls.
- **Implementation phase.** Phase 4F.
- **Contract or architectural changes.** `compartment` is already an allowed element kind. Automated AAAIM compartment annotation is not assumed.
- **Outstanding decisions.** Evaluate automated annotation support separately from manual curation. Do not reuse PathwayAnnotator pack compartment suggestions unless separately authorized.

### Model tab

- **Intended functionality.** Support inspection and manual curation of model-level annotations and metadata.
- **Dependencies and prerequisites.** Model identity, existing model annotations, and later model mutation.
- **Implementation phase.** Phase 4F.
- **Contract or architectural changes.** Model-level annotations are not currently first-class interchange elements.
- **Outstanding decisions.** Which metadata fields are in scope; whether Europe PMC or other live lookups are permitted.

### Bulk high-confidence acceptance

- **Intended functionality.** Allow acceptance of multiple eligible AAAIM recommendations in one action, after a scientifically justified eligibility policy exists.
- **Dependencies and prerequisites.** An AAAIM-specific eligibility policy. PathwayAnnotator high-confidence thresholds must not be transferred. Retrieval scores and provider confidence must not be treated as calibrated probabilities unless separately established.
- **Proposed implementation phase.** After the eligibility policy is approved. Not part of the current Phase 3 revisions.
- **Contract or architectural changes.** Bulk acceptance must still construct complete assertions from each proposal and leave engine results unchanged until export is authorized.
- **Outstanding decisions.** Eligibility criteria; whether abstentions or alternatives can ever qualify; how bulk acceptance interacts with existing model annotations.

## 5. Historical scope and revision record

The competitive benchmark and hybrid workstreams are superseded. Historical benchmark reproduction, shared comparative datasets, exposure and model-family clustering, competitive accuracy and non-inferiority testing, engine superiority gates, complementarity and oracle-union work, hybrid retrieval, cascades, routing and hybrid validation are outside the active roadmap. They require an explicit future scope change to return. [Historical roadmap v0.7](https://github.com/janisshin/AAAIM-PathwayAnnotator/blob/82ce6ce0228ba109251db21d6a23844ed92ef941/docs/ROADMAP.md)

Roadmap v1.0 supersedes v0.7 by making AAAIM the sole engine and organizing future work around GUI reuse, a stable interchange contract, an incremental prototype and integration, software validation, and optional distribution. Earlier revisions and evidence remain in Git history.

Roadmap v1.1 records independent Phase 0R acceptance and the proposed architecture submitted for Phase 1 review and Gate 1. [Phase 0R review](reviews/phase_0r_review.md) · [Phase 1 report](reports/phase_1_report.md)

Roadmap v1.2 records Phase 1 acceptance, Gate 1 approval, D014 and the Phase 2 interchange contract submitted for independent review. [Phase 1 review](reviews/phase_1_review.md) · [Phase 2 report](reports/phase_2_report.md)

Roadmap v1.3 records Phase 2 independent review, withheld Gate 2 approval, and Phase 2A contract-integrity corrections. [Phase 2 review](reviews/phase_2_review.md) · [Phase 2A report](reports/phase_2a_report.md)

Roadmap v1.4 records Phase 2A acceptance, Gate 2 approval, and the Phase 3 saved-output GUI review prototype submitted for independent review. Future phase objectives are unchanged. [Phase 2A review](reviews/phase_2a_review.md) · [Phase 3 report](reports/phase_3_report.md)

Roadmap v1.5 records the approved Phase 3 GUI revisions and the deferred completed-application features. Gate 3 remains unapproved. Phase 4 remains unauthorized. [Phase 3 revision report](reports/phase_3_revision_report.md)

Roadmap v1.6 records the Project Maintainer’s manual approval and the outstanding Gate 3 technical finding. It defines annotation progress relative to the working model and adds verification requirements for model application and saving. [Annotation progress](#save-annotated-model) · [Technical review](reports/phase_3_revision_report.md#10-independent-technical-review)

Roadmap v1.7 records Gate 3 closure and the approved Phase 4 sequence. [Gate 3 closure](reports/phase_3_revision_report.md#12-gate-3-closure)
