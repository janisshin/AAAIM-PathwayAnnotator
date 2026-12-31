# Phase 4A — Model Import and Session Management

## Roles and scope

The Project Maintainer has granted manual Gate 3 approval. The Scientific and Technical Reviewer has reviewed the published corrective checkpoint and defined the Phase 4 implementation sequence.

You are responsible for implementing the specified checkpoint, testing it, documenting it, and publishing it to GitHub for independent review.

Do not independently redesign the Phase 4 roadmap or expand the approved implementation scope.

## 1. Close Gate 3

Verify that the published Phase 3 branch `phase/3-gui-review-prototype` is at:

`05ff7d6c0b936aa0762526748c235301ca9e40d0`

Record formal Gate 3 closure in the appropriate project status, roadmap and phase report documents.

Distinguish between the Project Maintainer's manual approval, the independent source-level technical review, and the previously reported successful automated and browser tests. Do not claim additional independent runtime verification that did not occur.

Publish the closure documentation as a separate commit on the Phase 3 branch.

Do not merge into `main`.

## 2. Record the approved Phase 4 implementation sequence

Update the roadmap to reflect the following sequence:

- Phase 4A — Model import and session management.
- Phase 4B — Live species annotation.
- Phase 4C — Working-model annotation application, manual editing, and undo/redo.
- Phase 4D — Live reaction annotation and reviewed species evidence handoff.
- Phase 4E — Safe annotated-model export.
- Phase 4F — Compartments and Model tabs.

Retain online database search as an explicit future curation milestone. Retain bulk high-confidence acceptance as a deferred feature requiring an independently approved AAAIM confidence policy.

Preserve the existing Phase 5 and Phase 6 objectives.

Only Phase 4A is authorized for implementation in this prompt.

## 3. Create the Phase 4A development branch

Create `phase/4a-model-session` from the formally closed Phase 3 checkpoint.

Preserve the approved D014 architecture, existing frontend technology, saved-output prototype behavior, and independently pinned AAAIM dependency strategy.

## 4. Implement local SBML model import

Add a functional Open model control to the GUI.

Support user-selected local SBML files through the existing same-origin Python bridge.

Requirements:

- Use libSBML to parse and validate input models.
- Preserve the original uploaded bytes as an immutable session input.
- Preserve SBML identifiers, supplied names, compartment membership, existing annotation identifiers and resource URIs.
- Extract reaction participation, directionality and stoichiometry accurately.
- Populate the existing Molecules and Reactions interfaces from the imported model.
- Use stable model element identifiers rather than list positions.
- Record unsupported model formats or constructs explicitly.
- Reject malformed or unsupported models without destroying an existing valid session.
- Do not silently convert or rewrite the source model.
- Do not invoke AAAIM automatically when opening a model.
- Do not implement Antimony import in this checkpoint.

The existing saved-output fixture workflow must remain available for regression testing.

## 5. Implement initial model session management

Establish Python bridge ownership of the model session.

Provide:

- Unique session identity.
- Original model identity and content hash.
- Monotonically ordered authoritative session snapshots.
- A clear distinction between model contents, engine results and review decisions.
- Protection against stale requests and responses associated with an earlier model or session.
- Explicit handling of bridge restarts and invalidated sessions.
- Clear confirmation before discarding unsaved review activity when opening another model.

Preserve the Phase 3 response-ordering correction.

Retain existing security protections and ensure that model import does not expose arbitrary filesystem access. Apply reasonable upload limits, validate inputs, and maintain the approved loopback-only architecture.

Do not introduce persistent session storage in Phase 4A.

## 6. Adapt the GUI to imported models

Preserve the approved Phase 3 review interface and existing identification overview.

A successfully imported model that has not undergone AAAIM annotation must not be represented as an annotation failure or as an evaluated model with no candidates.

Introduce a distinct Not run lifecycle state for unevaluated entities, without fabricating an AAAIM engine status or changing the meaning of existing statuses.

Existing annotations must be displayed correctly.

Preserve the five-candidate GUI preview limit wherever saved recommendations are displayed.

Do not enable model mutation, live annotation, or export in this checkpoint. Existing saved-output review decisions must retain their Phase 3 semantics.

Preserve interchange contract 1.2 where possible. Any required contract changes must be explicitly documented, tested for compatibility, and identified for independent review. Do not silently change existing field semantics.

## 7. Verification

Add targeted automated tests and browser checks covering:

- Valid SBML import.
- Molecule and reaction counts matching the source model.
- Existing annotation visibility.
- Reaction participant navigation.
- Stable element identity.
- Import failure preserving the previous session.
- Opening a second model without leaking the earlier model's results or review state.
- Out-of-order responses across model sessions.
- Not run status representation.
- Source model immutability.
- Existing Phase 3 functionality and regression tests.

Verify libSBML availability and compatibility in the actual local development environment.

If a platform or dependency blocker prevents safe implementation, report it rather than silently changing the runtime environment or architectural approach.

Run the frontend release build and relevant automated test suite. Perform a browser smoke test using an actual small SBML model.

Do not make paid LLM calls, download large model resources, or execute AAAIM inference.

## 8. Documentation and publication

Create `docs/reports/phase_4a_report.md`, recording:

- Implementation details and changed files.
- Supported and unsupported model inputs.
- Session lifecycle and state representation.
- Any interchange contract changes.
- Test results and browser verification.
- Screenshots of the imported-model interface.
- Known limitations and unresolved technical issues.
- Deviations from the authorized requirements, if any.

Update the project status and roadmap.

Commit and push the Phase 4A implementation to GitHub, even if a documented technical blocker remains.

Return the GitHub branch URL, exact commit SHA, report location, verification results, and manual review instructions.

Verify that the published GitHub branch contains the intended commit.

Do not merge into `main`, begin Phase 4B, or declare Phase 4A independently approved.

Stop at the published checkpoint for Project Maintainer manual review and Scientific and Technical Reviewer independent verification.