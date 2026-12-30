# Phase 2A — Contract Integrity Corrections

## 1. Objective

Phase 2 has undergone independent scientific and technical review.

The overall implementation, architecture, dependency isolation and publication scope are satisfactory. However, four contract-integrity issues require correction before Gate 2 approval.

Implement only the targeted corrections described below.

Follow D012: Codex usage conservation.

Do not repeat Phase 2, redesign the interchange contract, or begin Phase 3.

## 2. Repository state and authorization

Companion repository:

`janisshin/AAAIM-PathwayAnnotator`

Reviewed Phase 2 branch:

`phase/2-annotation-interchange`

Reviewed starting commit:

`3703acad368c1fe79e1e3c7142e3ebe48e3c1e74`

Expected companion main:

`f8593c7483dbb64877b4c8c3985c979bbee340df`

Create:

`phase/2a-contract-integrity`

Base the new branch on the reviewed Phase 2 commit.

Verify the starting references before making changes.

This prompt authorizes targeted corrections to the interchange implementation, directly affected fixtures, focused regression tests, documentation and publication.

Do not modify companion main, previously reviewed branches, AAAIM or PathwayAnnotator.

## 3. Execution efficiency

Read only the relevant portions of:

- `companion/contract.py`
- `companion/adapter.py`
- `tests/test_interchange_contract.py`
- `docs/interchange_contract.md`
- Directly affected synthetic fixtures.

The independent review has already identified the relevant validation gaps.

Do not conduct another general code audit, upstream source investigation or architecture assessment.

Reuse existing functions and validation logic wherever practical.

Do not introduce new dependencies or validation frameworks.

Implement the smallest coherent correction for each issue, add focused regression tests, run the contract test suite and stop.

## 4. Required corrections

### Correction A — Proposal identity validation

**Observed issue**

`record_review_decision()` requires a `proposal_id`, but does not verify that the referenced proposal exists or belongs to the specified model element and annotation run.

**Required behavior**

- Assign or preserve unambiguous proposal identifiers for reviewable engine recommendations and alternatives.
- Verify that an engine-derived acceptance or rejection references an existing proposal.
- Verify that the proposal belongs to the specified model element and annotation run.
- Reject nonexistent or mismatched proposal references.
- Ensure an accepted engine proposal cannot authorize an unrelated annotation change through an inconsistent payload.
- Preserve the distinction between engine-derived review decisions and independently created manual edits.

Manual additions, removals and replacements must remain possible without fabricating an engine proposal.

Use the simplest identifier strategy consistent with the existing contract.

Do not introduce a separate proposal database or generalized identity framework.

Preserve candidate grouping, tied accessions and component relationships.

### Correction B — Annotation run identity validation

**Observed issue**

Review decisions are checked against model revision and model identity, but not against annotation run identity.

A decision from an older annotation run could therefore be treated as current when the model revision has not changed.

**Required behavior**

- Associate review decisions with the relevant annotation run.
- Verify run identity when recording or importing decisions.
- Reject or explicitly flag decisions referencing a different annotation run.
- Preserve the existing stale-model-revision behavior.
- Ensure stale decisions cannot be treated as current authorization for annotation changes.

Do not implement reaction dependency tracking, persistent sessions or live annotation orchestration.

### Correction C — Unknown model element handling

**Observed issue**

`translate_saved_outputs()` constructs species and reaction element lists using the union of authoritative snapshot IDs and saved-output IDs.

Consequently, a saved result referencing an unknown SId can introduce an element that does not exist in the authoritative model snapshot.

**Required behavior**

- Treat the supplied model snapshot as authoritative for element membership.
- Detect species rows, reaction rows and reaction evidence referencing unknown or mismatched model elements.
- Reject such inputs with a clear validation error, or explicitly quarantine the unmatched records outside the reviewable element collection.
- Never silently create biological model elements from annotation result rows.
- Preserve valid snapshot elements for which no annotation results were supplied.
- Preserve existing unavailable-result behavior for those elements.

Prefer a clear validation error over implementing a new quarantine subsystem unless the existing contract already supports an equally simple safe alternative.

### Correction D — Consistent validation during deserialization

**Observed issue**

`validate_document()` validates the shape of imported review decisions but does not enforce all identity and revision checks applied by `record_review_decision()`.

Consequently, serialized documents can bypass review-recording safeguards.

**Required behavior**

- Apply consistent review validation when recording decisions and loading serialized interchange documents.
- Validate model identity, model revision, annotation run identity, element existence and proposal ownership.
- Reject invalid decisions or preserve them only under an explicitly supported stale-decision representation.
- Do not trust a supplied `revision_status` without verifying it against the actual document identity.
- Prevent stale decisions from being represented as current.
- Preserve legitimate historical decisions explicitly marked stale where supported.
- Preserve engine recommendations and existing annotations unchanged.

Reuse a shared validation helper rather than duplicating validation logic across recording and deserialization.

Do not expand this correction into comprehensive schema validation unrelated to the identified issues.

## 5. Contract compatibility

Preserve the existing interchange structure and scientific semantics wherever possible.

The four corrections may require small additions to proposal and review-decision fields.

Because contract `1.0` has been published but has not passed Gate 2:

- Prefer the smallest compatible revision.
- Increment the contract version if required fields or interpretation change incompatibly.
- Document any compatibility implications.
- Update only directly affected synthetic fixtures.
- Do not silently interpret missing annotation-run identity as current.
- Do not introduce a migration framework for this pre-Gate-2 prototype.

Report the resulting contract version and rationale.

## 6. Focused regression tests

Extend the existing contract test suite.

Add the minimum tests necessary to demonstrate:

1. A valid engine proposal can be accepted or rejected.
2. A nonexistent proposal reference is rejected.
3. A proposal belonging to another model element is rejected.
4. An accepted proposal cannot authorize unrelated annotation changes.
5. A review decision from another annotation run is rejected or explicitly marked stale, even when the model revision is unchanged.
6. Unknown species, reaction and reaction-evidence SIds cannot introduce reviewable model elements.
7. Snapshot elements without annotation results remain represented.
8. Deserialization cannot bypass proposal, element, model or run validation.
9. An imported stale decision cannot falsely claim current status.
10. Legitimate manual edits remain supported without requiring a fabricated engine proposal.

Use parameterized tests and existing fixtures where practical.

Retain the existing 22 tests and their intended behavioral coverage. Update fixture-dependent assertions only where necessary for the corrected contract.

Run:

`py -3.12 -m pytest tests/test_interchange_contract.py -q`

Use the existing Python and pytest environment.

Do not run AAAIM tests, inference, frontend builds or unrelated test suites.

## 7. Documentation

Create:

`docs/reviews/phase_2_review.md`

Record the independent review findings:

- Published Phase 2 branch SHA verified.
- Accepted Phase 1 baseline verified.
- One forward commit containing 18 authorized files.
- Companion main unchanged.
- Overall architecture and dependency isolation satisfactory.
- Four contract-integrity corrections required.
- Gate 2 approval withheld pending correction and independent review.

Distinguish the Execution Agent's reported 22 passing tests from the Scientific and Technical Reviewer's static source inspection.

Do not claim independent execution of those tests.

Preserve the historical Phase 2 report unchanged.

Create:

`docs/prompts/phase_2a.md`

Preserve this authorized prompt.

Create:

`docs/reports/phase_2a_report.md`

Keep this report concise. Include:

- The four corrections and their implementation locations.
- Regression test coverage and results.
- Contract version and compatibility implications.
- Changed files.
- Any unresolved limitations.
- Acceptance checklist.

Update:

- `docs/interchange_contract.md` — only affected contract semantics.
- `docs/PROJECT_STATUS.md` — Phase 2A completed or partially completed, awaiting independent review.
- `docs/ROADMAP.md` — increment to v1.3 and record Phase 2A as a corrective step within Phase 2.

Do not alter the approved product scope, architecture or subsequent phase objectives.

Do not record Gate 2 approval.

## 8. Authorized file scope

Modify only:

- `companion/contract.py`
- `companion/adapter.py`
- `companion/__init__.py`, only if necessary for versioning or exports.
- Directly affected existing synthetic fixtures.
- `tests/test_interchange_contract.py`
- The six documentation files specified in Section 7.

Do not create additional implementation modules unless a material blocker makes this necessary and the Project Maintainer approves.

## 9. Explicitly excluded work

Do not:

- Redesign the interchange architecture.
- Conduct another comprehensive code audit.
- Investigate unrelated edge cases.
- Introduce a formal schema framework.
- Introduce new dependencies.
- Expand AAAIM source-output coverage.
- Install AAAIM.
- Run inference or benchmarks.
- Import PathwayAnnotator source.
- Implement the frontend or local service.
- Implement SBML parsing or export.
- Implement persistent storage.
- Modify protected repositories.
- Begin Phase 3.

If an unrelated issue is discovered, briefly document it only if material. Do not expand the implementation scope without approval.

## 10. Publication and verification

Publish the corrections to:

`phase/2a-contract-integrity`

Use explicitly scoped staging.

Verify:

- All four identified issues are corrected.
- Existing contract behavior remains covered.
- Focused regression tests pass.
- Only authorized files changed.
- D012, D013 and D014 remain intact.
- No credentials, restricted data or unnecessary personal identifiers were introduced.
- Companion main and previous phase branches remain unchanged.
- Protected engine repositories remain unchanged.

Use an authorized Git identity.

Commit and push the scoped deliverables.

Independently verify that the remote branch HEAD matches the intended local commit SHA.

Do not merge, force-push, create pull requests, tag or release.

If publication or verification fails, report the blocker and stop.

## 11. Acceptance criteria

Report PASS, FAIL, UNVERIFIED or NOT APPLICABLE for:

- Phase 2 independent review findings recorded.
- Proposal existence and ownership validated.
- Engine-derived acceptance payloads bound to the referenced proposal.
- Annotation run identity validated.
- Unknown model element references handled safely.
- Deserialization and review recording enforce consistent validation.
- Stale decisions cannot be treated as current.
- Manual editing remains supported.
- Existing annotation and recommendation semantics preserved.
- Existing and new contract tests passed.
- Contract compatibility implications documented.
- D012, D013 and D014 preserved.
- Authorized deliverables published.
- Remote SHA independently verified.
- Protected repositories preserved.
- No unauthorized implementation performed.

Do not claim GUI compatibility, live AAAIM integration or SBML export fidelity.

## 12. Completion handoff

Return a concise summary containing:

- Phase 2A completion status.
- Resolution of each of the four identified issues.
- Resulting contract version.
- Test command and total pass/fail counts.
- Changed files.
- Starting and final commit SHAs.
- Independently verified remote SHA.
- Commit-pinned links to corrected implementation, tests, specification and report.
- Failed or unverified acceptance criteria.
- Any deviations from this prompt.

Do not paste the complete implementation into the conversation.

Stop after publication and verification.

Await independent review, Gate 2 approval and explicit authorization before beginning Phase 3.
