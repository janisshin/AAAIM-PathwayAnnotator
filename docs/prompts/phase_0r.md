# Phase 0R — Project Scope Revision and Roadmap v1.0

## 1. Objective

The Project Maintainer has approved a fundamental revision of the project's scope.

The project is no longer intended to compare AAAIM and PathwayAnnotator as competing annotation engines.

The revised objective is to develop an optional GUI extension for AAAIM by adapting PathwayAnnotator's graphical interface and human-in-the-loop annotation review functionality.

**AAAIM is the sole computational annotation backbone. PathwayAnnotator contributes GUI and curation functionality, not annotation algorithms.**

The engine selection decision has been made by the Project Maintainer and is not contingent on comparative benchmark results.

This phase is strictly a documentation and project governance update.

Follow approved decision D012: Codex usage conservation.

## 2. Repository state and authorization

Companion repository:

`janisshin/AAAIM-PathwayAnnotator`

Latest independently accepted branch:

`phase/0d-aaaim-evidence-consolidation`

Accepted commit:

`82ce6ce0228ba109251db21d6a23844ed92ef941`

Expected companion main:

`f8593c7483dbb64877b4c8c3985c979bbee340df`

Create:

`phase/0r-scope-revision`

Base the new branch on the accepted Phase 0D commit.

Verify the expected starting references before making changes.

This prompt authorizes only the documentation changes and publication specified below.

Do not modify AAAIM, PathwayAnnotator, companion main or previously reviewed phase branches.

Use neutral role identifiers throughout:

- Project Maintainer
- Scientific and Technical Reviewer
- Execution Agent

## 3. Execution efficiency

This is a lightweight administrative task.

Read only the existing:

- `README.md`
- `docs/ROADMAP.md`
- `docs/PROJECT_STATUS.md`
- `docs/DECISIONS.md`
- `docs/WORKFLOW.md`
- Relevant portions of `docs/reports/phase_0d_report.md`

Do not repeat earlier technical or scientific audits.

Do not inspect engine implementation code, benchmark datasets, checkpoints or individual predictions.

The Project Maintainer's scope decision is authoritative. No additional investigation is needed to justify the selection of AAAIM.

## 4. Record the revised project direction

Add approved decision D013 to `docs/DECISIONS.md`.

Suggested title:

**D013 — AAAIM annotation backbone and PathwayAnnotator GUI integration**

Record the following decisions:

1. AAAIM is the sole computational annotation engine for the intended extension.
2. PathwayAnnotator contributes reusable graphical interface, model presentation, annotation review, acceptance, rejection and editing functionality.
3. PathwayAnnotator's native annotation algorithms and knowledge pack are not intended dependencies of the annotation pipeline.
4. The extension must preserve AAAIM's existing annotation capabilities, including its broader support for chemicals, proteins, genes, complexes and reactions, subject to the capabilities of the selected AAAIM configuration.
5. Standalone AAAIM must remain usable without the GUI extension.
6. The companion repository remains the development location for the extension.
7. Comparative benchmarking, competitive engine selection and hybrid annotation development are removed from the active project scope.
8. Existing AAAIM scientific results, manuscript artifacts and protected branches remain unchanged.
9. D012 remains a permanent project-wide execution requirement.
10. Future investigations must directly support the revised GUI integration objective.

Record that the Project Maintainer no longer considers comparative engine performance a necessary prerequisite for the intended product.

PathwayAnnotator's published benchmark has documented development-set exposure and unresolved historical provenance limitations. These findings constrain interpretation of its reported performance but do not establish that its algorithm is inferior or that a scientifically valid new comparison would be impossible.

No such comparison is required for the revised project.

Preserve historical decisions. Explicitly mark conflicting portions of earlier decisions as superseded by D013 rather than deleting or silently rewriting them.

## 5. Preserve completed work

Retain all previously published reports, prompts, reviews, commits and branches.

Record the following disposition:

| Historical phase | Revised disposition |
|---|---|
| Phase 0A — Repository inventory | Accepted; reusable foundation |
| Phase 0A.1 — Documentation initialization | Accepted |
| Phase 0B — PathwayAnnotator architecture audit | Accepted; GUI and model-editing findings remain relevant |
| Phase 0C — PathwayAnnotator benchmark audit | Accepted; historical scientific investigation |
| Phase 0D — AAAIM evidence consolidation | Accepted; configurations, interfaces and regression evidence remain relevant |
| Phase 0E — Consolidated comparative assessment | Reviewer assessment completed in conversation; comparative recommendations superseded |
| Phase 0F — Comparative protocol approval | Cancelled and replaced by the revised integration planning process |
| Phase 0R — Scope revision | Current documentation task |

Phase 0E was not published to GitHub. Do not fabricate a previously published report or claim that it was committed.

Do not publish the full superseded Phase 0E comparative assessment merely for completeness.

Preserve its relevant integration conclusions through the revised roadmap.

## 6. Record Phase 0D independent acceptance

Create:

`docs/reviews/phase_0d_review.md`

Record that the Scientific and Technical Reviewer independently:

- Verified the published Phase 0D commit.
- Verified the reviewed Phase 0C parent.
- Verified the five authorized Markdown changes.
- Verified the remote branch SHA and unchanged companion main.
- Reviewed the consolidated AAAIM evidence report.
- Cross-checked the public AAAIM workflow descriptions against pinned upstream documentation.
- Accepted the distinction between public annotation workflows and frozen manuscript configurations.
- Accepted the artifact reuse recommendations.
- Accepted the documented evaluation limitations.
- Approved Phase 0D without corrective work.

Resolve the publication and remote SHA verification items that were pending when the execution report was drafted.

Do not modify the historical Phase 0D execution report.

Clarify that the subsequent scope change supersedes the comparative purpose of some Phase 0D findings without invalidating the accepted report.

## 7. Replace the active roadmap with v1.0

Update `docs/ROADMAP.md` to version 1.0.

The active roadmap must be organized around the following phases.

### Phase 0 — Project foundation and scope revision

Preserve the accepted historical investigations and record D013.

Reuse the established repository organization, source pins, architecture findings, licensing inventory and AAAIM evidence.

No additional comparative investigation is required.

### Phase 1 — Targeted GUI integration design

Determine how to adapt PathwayAnnotator's GUI and curation workflow to consume AAAIM annotation outputs.

Reuse Phase 0B findings rather than repeating its architecture audit.

Investigate only integration-relevant questions:

- Which GUI components can be reused directly?
- Which components depend on PathwayAnnotator's native annotation engine?
- Which components depend on pack-local identifiers or knowledge-pack data?
- How can those dependencies be removed, replaced or abstracted?
- How can AAAIM's broader biological entity types be represented?
- How should Python-based AAAIM communicate with the adapted Rust/WASM interface?
- Which model import, editing and export components can be retained?
- What licensing and attribution obligations apply to reused code?

Do not assume that the complete PathwayAnnotator application must be forked or embedded unchanged.

Compare implementation approaches only insofar as they affect integration feasibility, maintainability and development effort.

Deliverables:

- Targeted GUI component reuse map.
- Integration architecture recommendation.
- Dependency and licensing assessment.
- Minimal prototype implementation plan.

**Gate 1:** Project Maintainer and Scientific and Technical Reviewer approve the architecture before substantial implementation.

### Phase 2 — AAAIM annotation interchange contract

Establish a stable interface between AAAIM and the GUI.

First inspect AAAIM's existing public interfaces and output structures. Reuse them wherever practical.

The contract should support, where available:

- Stable model element identifiers.
- Species and reaction distinctions.
- Biological entity classifications.
- Candidate annotations.
- Database namespaces and accessions.
- Candidate descriptions.
- Retrieval ranks and scores.
- Selected or recommended annotations.
- Supporting evidence.
- Annotation provenance.
- Abstention and exclusion states.
- Technical failure states.
- Existing model annotations.
- User review and acceptance state.

Preserve distinctions between retrieval scores, model confidence and calibrated probabilities. Do not invent confidence values for outputs that lack them.

The interchange contract must not require PathwayAnnotator's native knowledge pack to represent AAAIM candidates.

Use existing cleared AAAIM outputs and small synthetic fixtures for contract testing where possible.

Deliverables:

- Versioned interchange specification.
- Minimal adapter implementation.
- Representative fixtures.
- Automated contract tests.

**Gate 2:** Verify that the contract faithfully represents AAAIM outputs without changing annotation behavior.

### Phase 3 — GUI review prototype

Implement the smallest useful PathwayAnnotator-derived annotation review interface.

Initially use saved AAAIM outputs or cleared fixtures rather than live inference.

Support:

- Model element navigation.
- Species and reaction inspection.
- Entity-type presentation.
- AAAIM recommendations and alternative candidates.
- Evidence and provenance display.
- Annotation acceptance.
- Annotation rejection.
- Manual annotation editing.
- Review status tracking.

Retain useful existing GUI behavior where appropriate.

Ensure that protein, gene and complex annotations are not constrained by PathwayAnnotator's original metabolic knowledge representation.

Do not implement PathwayAnnotator's native annotation algorithms or hybrid annotation methods.

Deliverable:

A working GUI prototype that can review AAAIM-generated annotations independently of live inference.

**Gate 3:** Approve the review workflow and verify that the prototype accurately presents AAAIM results.

### Phase 4 — Live AAAIM integration

Connect the GUI prototype to actual AAAIM execution.

Support:

- Biological model import.
- AAAIM species annotation.
- AAAIM reaction annotation.
- Appropriate configuration and provider selection.
- Progress reporting.
- Cancellation.
- Error reporting and recovery.
- Annotation review and acceptance.
- Annotated model export.

Determine how accepted or corrected species annotations should be supplied to AAAIM's downstream reaction annotation workflow.

Preserve AAAIM's scientific annotation behavior.

Keep user review state distinct from engine predictions.

Avoid unnecessary repeated inference. Reuse valid intermediate results when inputs and configuration have not changed.

Where external LLM providers are supported, ensure that data transmission is explicit and that credentials are handled securely.

Do not introduce new annotation algorithms merely to facilitate GUI integration.

Deliverable:

A functional end-to-end AAAIM GUI extension.

**Gate 4:** Verify the complete import, annotation, review and export workflow.

### Phase 5 — Integration validation and regression testing

Perform software validation rather than competitive scientific benchmarking.

Reuse existing AAAIM case studies, regression fixtures and saved outputs wherever suitable.

Required testing areas:

1. **Annotation parity:** Equivalent AAAIM inputs and configurations produce equivalent results through standalone and GUI-integrated execution, accounting for documented stochastic behavior.
2. **Candidate fidelity:** Candidate identifiers, rankings, evidence and provenance are represented correctly.
3. **Review correctness:** Acceptance, rejection and editing produce the intended annotation changes.
4. **Entity coverage:** Supported chemical, protein, gene, complex and reaction annotations are represented correctly.
5. **Existing annotations:** Preexisting annotations are preserved unless explicitly modified.
6. **SBML fidelity:** Model mathematics, biological semantics, identifiers, compartments, reaction definitions and supported metadata remain intact.
7. **Export safety:** Only authorized annotation changes are written.
8. **Failure recovery:** Interrupted or failed jobs do not corrupt models or review state.
9. **Dependency isolation:** Standalone AAAIM remains usable without GUI dependencies.
10. **Basic usability:** The annotation review workflow is understandable and functional.

Use May–Sershen and Cook–Antotate as existing regression fixtures where appropriate.

Supplement them with small targeted fixtures only when an important integration behavior is not covered.

Do not construct a new large benchmark or repeat completed scientific experiments.

Deliverables:

- Automated integration and regression tests.
- Documented validation results.
- Known limitations.
- Release-readiness assessment.

**Gate 5:** Approve software correctness and model-preservation behavior before release preparation.

### Phase 6 — Packaging, documentation and release

Determine the most appropriate distribution mechanism for the optional AAAIM GUI extension.

Preserve standalone AAAIM installation and execution.

Possible installation and launch interfaces include:

`pip install "aaaim[gui]"`

`aaaim studio`

These are illustrative product goals, not approved implementation decisions.

The final packaging mechanism should follow the approved architecture and minimize unnecessary dependencies.

Address:

- Installation and launch.
- Supported platforms.
- Local and external model configuration.
- Dependency management.
- User documentation.
- Troubleshooting.
- Licensing and attribution.
- Distribution permissions.
- Version compatibility.
- Release procedures.

Do not redistribute PathwayAnnotator knowledge-pack resources unless independently justified and authorized. The intended architecture should not require them.

Deliverables:

- Installable optional GUI extension.
- User and developer documentation.
- Release artifacts.
- Compatibility and licensing records.

**Gate 6:** Project Maintainer approval is required before merging, tagging, publishing or releasing the extension.

## 8. Explicitly remove obsolete workstreams

Remove the following from the active roadmap:

- PathwayAnnotator historical benchmark reproduction.
- AAAIM versus PathwayAnnotator head-to-head benchmarking.
- Shared comparative benchmark construction.
- Cross-engine training and dictionary exposure investigations.
- Comparative model-family clustering.
- Competitive annotation accuracy analysis.
- Comparative non-inferiority testing.
- Engine superiority decision gates.
- Complementarity and oracle-union analysis.
- Hybrid candidate retrieval.
- Deterministic-first annotation cascades.
- Multi-engine routing.
- Hybrid algorithm validation.

These activities are superseded, not deferred prerequisites.

They may be reconsidered only through a future explicit scope change approved by the Project Maintainer.

Preserve the historical roadmap through Git history. Do not retain the obsolete workstreams as active tasks in v1.0.

## 9. Preserve permanent project safeguards

Carry forward the following requirements:

### Codex usage conservation

D012 remains fully applicable.

- Reuse existing findings.
- Inspect only relevant source files.
- Perform the minimum sufficient investigation.
- Prototype incrementally.
- Avoid redundant documentation.
- Avoid unnecessary model inference.
- Obtain approval before substantial additional investigations.
- Stop when sufficient evidence exists for the current decision.

### Repository protection

- Develop in the companion repository.
- Preserve AAAIM's existing manuscript and benchmark artifacts.
- Preserve protected branches and worktrees.
- Do not modify upstream AAAIM or PathwayAnnotator without separate authorization.

### Publication and review

- Publish authorized phase deliverables to dedicated GitHub branches.
- Verify remote commit SHAs.
- Preserve version-controlled execution prompts and reports.
- Require independent review at phase gates.
- Do not merge or release without explicit approval.

### Scientific integrity

- Preserve AAAIM's annotation behavior.
- Do not silently change annotation algorithms, models, reference resources or selection policies.
- Distinguish software integration changes from scientific method changes.
- Preserve annotation provenance and uncertainty.
- Ensure user-approved annotation changes do not alter model semantics.

## 10. Update project documentation

Update `README.md` to describe the revised project accurately.

The README should communicate:

- The extension uses AAAIM as its annotation engine.
- The graphical review workflow is adapted from PathwayAnnotator.
- The objective is user-friendly, human-in-the-loop biological model annotation.
- Standalone AAAIM remains independent.
- The extension is under development.
- The project is no longer a competitive annotation benchmark or hybrid engine project.

Do not claim that the extension is already implemented or installable.

Update `docs/PROJECT_STATUS.md` to record:

- Phase 0D independently accepted.
- Original comparative workstream superseded.
- D013 approved by the Project Maintainer.
- Roadmap v1.0 established.
- Phase 0R completed and awaiting independent review.
- Revised Phase 1 is the next proposed execution phase.
- No implementation phase has yet been authorized.

Update `docs/WORKFLOW.md` only where necessary to remove obsolete comparative assumptions and reflect the revised phase structure.

Preserve existing publication, review, repository protection and execution-efficiency requirements.

## 11. Authorized deliverables

Create or update only:

1. `README.md`
2. `docs/ROADMAP.md`
3. `docs/PROJECT_STATUS.md`
4. `docs/DECISIONS.md`
5. `docs/WORKFLOW.md` — only if necessary
6. `docs/reviews/phase_0d_review.md`
7. `docs/prompts/phase_0r.md`
8. `docs/reports/phase_0r_report.md`

The Phase 0R report should be concise.

Include:

- Scope change summary.
- Superseded workstreams.
- Retained historical evidence.
- Revised phase structure.
- Changed files.
- Acceptance checklist.
- Outstanding decisions for revised Phase 1.

Do not create additional audit documents, architecture specifications or implementation plans during this phase.

## 12. Explicitly prohibited work

Do not:

- Run annotation engines.
- Reproduce benchmarks.
- Inspect held-out datasets.
- Download checkpoints or knowledge packs.
- Install dependencies.
- Create engine checkouts.
- Implement adapters.
- Modify GUI code.
- Modify annotation algorithms.
- Select a final integration architecture.
- Select a final packaging mechanism.
- Modify historical reports or prompts.
- Modify previously reviewed branches.
- Begin revised Phase 1.

This phase requires documentation changes only.

## 13. Publication and verification

Publish the authorized documentation to:

`phase/0r-scope-revision`

Use explicitly scoped staging.

Perform targeted verification that:

- Only authorized documentation changed.
- The revised roadmap consistently identifies AAAIM as the sole annotation backbone.
- PathwayAnnotator is described as the source of GUI and curation functionality.
- No obsolete comparative workstreams remain active.
- Historical decisions are preserved with explicit supersession where appropriate.
- D012 remains intact.
- No unnecessary personal identifiers were introduced.
- Internal documentation links remain valid.
- Protected repositories and branches remain unchanged.

Use an authorized Git identity. Request approval once if reuse of the previously approved no-reply identity requires authorization.

Commit and push the documentation.

Independently verify that the remote branch HEAD matches the intended local commit SHA.

Do not merge, force-push, create pull requests, tag or release.

If publication or verification fails, report the blocker and stop.

## 14. Acceptance criteria

Report PASS, FAIL, UNVERIFIED or NOT APPLICABLE for:

- Revised product objective documented.
- AAAIM established as sole annotation engine.
- PathwayAnnotator restricted to GUI and curation functionality.
- D013 recorded.
- Conflicting historical decisions explicitly superseded.
- Roadmap v1.0 established.
- Obsolete comparative workstreams removed.
- Historical evidence preserved.
- Phase 0D independent acceptance recorded.
- D012 preserved.
- README and project status consistent with the revised scope.
- Repository protection maintained.
- Authorized documentation published.
- Remote SHA independently verified.
- No unauthorized implementation or experiments performed.

## 15. Completion handoff

Return a concise summary containing:

- Phase 0R completion status.
- Revised project objective.
- New roadmap phases.
- Superseded workstreams.
- Changed files.
- Starting and final commit SHAs.
- Independently verified remote SHA.
- Commit-pinned links to the revised roadmap, D013, README, project status, review and report.
- Any failed or unverified acceptance criteria.
- Any deviations from this prompt.

Do not paste the complete revised roadmap into the conversation.

Stop after publication and verification.

Await independent review and explicit authorization before beginning revised Phase 1.