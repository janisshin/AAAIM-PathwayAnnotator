# Phase 2 — AAAIM Annotation Interchange Contract

## 1. Objective

Phase 1 has passed independent scientific and technical review, and the Project Maintainer has approved the recommended architecture at Gate 1.

Implement the minimum versioned interchange contract and saved-output adapter needed to represent AAAIM annotation results in the future PathwayAnnotator-derived GUI.

AAAIM remains the sole computational annotation engine under D013.

Follow D012: Codex usage conservation.

This is a narrowly scoped implementation phase. Do not begin frontend development or live annotation integration.

## 2. Repository state and authorization

Companion repository:

`janisshin/AAAIM-PathwayAnnotator`

Accepted starting branch:

`phase/1-gui-integration-design`

Accepted starting commit:

`e082a5023fadd525468e9f5d5b6df73a693a178b`

Expected companion main:

`f8593c7483dbb64877b4c8c3985c979bbee340df`

Create:

`phase/2-annotation-interchange`

Base the new branch on the accepted Phase 1 commit.

Verify the starting references before making changes.

This prompt authorizes:

- Recording Phase 1 acceptance and Gate 1 approval.
- Targeted inspection of existing AAAIM output structures.
- Implementation of the minimum interchange contract.
- Implementation of a saved-output translation adapter.
- Creation of small synthetic fixtures.
- Focused automated contract tests.
- Scoped documentation and GitHub publication.

Do not modify upstream AAAIM, PathwayAnnotator, companion main or previously reviewed branches.

Use neutral role identifiers throughout.

## 3. Execution efficiency

Use the accepted Phase 1 architecture report as the implementation guide.

Do not repeat architecture investigations.

Read only the relevant portions of:

- `docs/ROADMAP.md`
- `docs/DECISIONS.md`
- `docs/PROJECT_STATUS.md`
- `docs/reports/phase_1_report.md`

Inspect AAAIM source only where necessary to establish actual output field names, types, semantics or translation behavior.

Use existing dependencies and testing tools where practical.

Prefer simple Python data structures and standard serialization mechanisms over introducing additional frameworks.

Do not install AAAIM or its full inference dependency stack merely to translate saved results.

Do not restore historical benchmark archives or download model resources.

Once the minimum contract and adapter satisfy the acceptance tests, stop implementation.

Avoid speculative abstractions, extensive future-proofing and redundant documentation.

## 4. Record Phase 1 acceptance and Gate 1 approval

Create:

`docs/reviews/phase_1_review.md`

Record that the Scientific and Technical Reviewer independently:

- Verified the published Phase 1 commit and remote branch SHA.
- Verified the accepted Phase 0R parent.
- Verified one forward commit containing five authorized Markdown files.
- Verified that companion main remained unchanged.
- Reviewed the proposed architecture, component reuse map, AAAIM interfaces, model ownership and export strategy.
- Accepted Phase 1 without corrective work.
- Recommended Gate 1 approval.

Record that the Project Maintainer subsequently approved the architecture.

Runtime compatibility, frontend extraction and SBML round-trip fidelity remain unverified.

Do not modify the historical Phase 1 report.

Add approved decision:

**D014 — GUI integration architecture**

Record the following:

1. Selectively reuse PathwayAnnotator's Rust/Leptos/WASM presentation and curation components.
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

PathwayAnnotator:

`f3c4448ec78f5bad22b734b076f4e37ab62bd8bd`

AAAIM:

`fdbd0ab5d23809bb59b7e0cb4b0e77323a4eec2f`

The architecture is approved, but runtime feasibility remains subject to implementation testing.

No final web framework, packaging mechanism or SBML writer implementation has been approved.

## 5. Define the minimum interchange contract

Create a versioned, JSON-serializable interchange contract.

Use a simple initial contract version, such as `1.0`.

The contract must support the following information groups.

### A. Model and result identity

Represent:

- Model or session identifier.
- Model revision or input fingerprint.
- Annotation run identifier.
- Contract version.
- Relevant annotation configuration and provenance, when available.

Use stable model element identity based on:

- Model/session identity.
- Model revision.
- Element kind.
- SBML SId.

Do not use list positions or PathwayAnnotator pack-local identifiers as biological model identity.

### B. Biological model elements

Support:

- Species.
- Reactions.
- Display names.
- Compartments, where relevant.
- Reaction participants and stoichiometric information needed for presentation.

Represent biological entity classifications supported by AAAIM, including chemicals, proteins, genes and complexes.

Allow unknown or unavailable classifications without inventing values.

Do not implement a second biological model parser or full SBML representation.

### C. Existing annotations

Represent existing model annotations separately from AAAIM recommendations.

Preserve relevant:

- Database namespaces.
- Accessions or resource URIs.
- Biological qualifiers.
- Component relationships.

Do not assume that every species has exactly one annotation.

### D. AAAIM annotation results

Represent, where available:

- Recommended annotations.
- Alternative candidates.
- Database namespaces and accessions.
- Candidate descriptions.
- Entity classifications.
- Candidate rank.
- Retrieval scores.
- Supporting evidence.
- Qualifiers and component relationships.
- Annotation provenance.

Preserve meaningful distinctions between:

- Alternative candidate identities.
- Multiple annotations belonging to one recommendation.
- Components of a biological complex.
- Existing model annotations.
- Selected recommendations.

Do not flatten component relationships into independent whole-entity identity assertions.

Do not interpret retrieval scores as calibrated probabilities.

Do not manufacture missing candidates, evidence, confidence, qualifiers or provenance.

### E. Annotation status

Represent the meaningful result states supported by the source outputs, including:

- Recommendation available.
- Abstention.
- No candidate available.
- Structural exclusion.
- Unsupported or unavailable result.
- Technical failure.

Where the source does not distinguish these states, preserve the uncertainty rather than assigning a more specific reason.

### F. User review decisions

Define a separate representation for:

- Unreviewed.
- Accepted.
- Rejected.
- Manually edited.

Support explicit proposed annotation additions, removals or replacements.

A rejection must not imply removal of an existing annotation.

Acceptance must not imply removal of unrelated annotations.

Manual edits must remain distinguishable from AAAIM-generated recommendations.

Review decisions must reference the relevant model revision and proposal identity.

Keep the original engine recommendation unchanged when a review decision is recorded.

Do not implement a persistent review database or complete editing service.

## 6. Implement the saved-output adapter

Implement a small Python adapter that translates representative AAAIM saved-output structures into the interchange contract.

Use the accepted Phase 1 source findings to identify the relevant species and reaction output interfaces.

Inspect the pinned AAAIM implementation only when necessary to confirm source semantics.

Support:

- Representative species recommendations.
- Nonchemical species annotations.
- Multiple candidate identities.
- Component-aware annotations.
- Representative reaction recommendations.
- Alternative reaction candidates, where exposed.
- Explicit abstentions and other available result states.
- Missing optional fields.

Use the actual source field names and meanings rather than inventing an idealized AAAIM output format.

If different AAAIM outputs expose different levels of detail, translate only what each output actually provides.

Document any source information that cannot yet be represented faithfully.

If a scientifically meaningful field cannot be translated without ambiguity, do not silently discard or reinterpret it.

Keep the adapter independent of live inference, external APIs, model weights and PathwayAnnotator resources.

Do not implement live AAAIM execution.

## 7. Create minimum representative fixtures

Use one small synthetic SBML model and a minimal set of saved-output fixtures.

The fixtures should collectively cover:

- A chemical species.
- A protein or gene.
- A complex with component-level annotations.
- A species with alternative candidate identities.
- A reaction recommendation.
- An abstention or unavailable recommendation.
- An existing annotation.
- A result with missing optional evidence or confidence.

Where actual source outputs do not support a particular combination, use a separate contract-level synthetic fixture rather than fabricating an AAAIM-native output.

Clearly label synthetic data.

Use existing cleared outputs only if they provide necessary coverage more efficiently than constructing a small fixture.

Do not access protected held-out results or restore private case-study archives.

## 8. Implement focused contract tests

Create the minimum automated tests needed to establish the following behaviors:

1. Representative species and reaction outputs translate successfully.
2. Translated results serialize and deserialize without losing required information.
3. Model elements are matched by stable identity rather than list position.
4. Chemical and nonchemical annotations are represented correctly.
5. Alternative identities remain distinct from complex components.
6. Qualifier and namespace information is preserved where supplied.
7. Missing optional fields remain missing or explicitly unknown.
8. Retrieval scores are not converted into invented confidence probabilities.
9. Abstentions and available failure states remain distinguishable.
10. User review decisions do not mutate original engine recommendations.
11. Rejection does not imply deletion of existing annotations.
12. Review decisions associated with stale or mismatched model revisions are rejected or explicitly flagged.

Use parameterized tests or shared fixtures where they reduce duplication.

Run only the new contract tests and directly relevant existing companion tests.

Do not run the full AAAIM test suite.

Do not perform SBML export or round-trip validation during this phase.

## 9. Implementation boundaries

Use the approved repository organization as a starting point:

- `companion/` — interchange representation and saved-output adapter.
- `fixtures/` — small synthetic model and result fixtures.
- `tests/` — focused contract tests.

Choose the smallest practical file structure.

Do not introduce unnecessary architectural layers.

The implementation should be usable without:

- PathwayAnnotator's native annotation engine.
- PathwayAnnotator's knowledge pack.
- Rust or WASM compilation.
- A running web service.
- An installed LLM.
- API credentials.
- Live AAAIM inference.

A formal JSON Schema, additional validation framework or generated client is not required unless necessary for the minimum implementation.

Do not implement a generic multi-engine provider framework.

## 10. Documentation deliverables

Create or update:

- `docs/reviews/phase_1_review.md`
- `docs/DECISIONS.md`
- `docs/prompts/phase_2.md`
- `docs/reports/phase_2_report.md`
- `docs/PROJECT_STATUS.md`
- `docs/ROADMAP.md`

Also create one concise interchange contract specification under `docs/`.

Increment the roadmap to v1.2.

The contract specification should document:

- Contract version.
- Required and optional fields.
- Field semantics.
- Identity and revision rules.
- Candidate and component relationships.
- Review decision semantics.
- Source-output mapping.
- Known limitations.

Avoid duplicating the implementation or tests in documentation.

The Phase 2 report should summarize:

- Implemented contract and adapter.
- Fixtures.
- Test results.
- Source mappings and limitations.
- Changed files.
- Acceptance criteria.
- Outstanding Phase 3 integration considerations.

Update project status to reflect:

- Phase 1 accepted.
- Gate 1 approved.
- D014 established.
- Phase 2 completed or partially completed.
- Phase 2 awaiting independent review and Gate 2 approval.
- Phase 3 remains unauthorized.

## 11. Explicitly excluded work

Do not:

- Repeat the Phase 1 architecture assessment.
- Reopen competitive benchmarking.
- Run annotation engines.
- Download model weights or knowledge packs.
- Install the full AAAIM inference stack.
- Train or fine-tune models.
- Import PathwayAnnotator frontend source.
- Build or compile Rust/WASM.
- Implement the frontend.
- Implement the local web service.
- Implement live annotation jobs.
- Implement final SBML editing or export.
- Implement persistent session storage.
- Modify AAAIM annotation algorithms.
- Inspect protected benchmark predictions.
- Finalize packaging.
- Begin Phase 3.

If an additional investigation or dependency is genuinely necessary, explain the blocker and request approval before substantially expanding the task.

## 12. Publication and verification

Publish the authorized implementation, fixtures, tests and documentation to:

`phase/2-annotation-interchange`

Use explicitly scoped staging.

Verify:

- Only authorized files changed.
- New contract tests pass.
- Synthetic fixtures are clearly identified.
- No protected benchmark data or restricted resources were included.
- No credentials or unnecessary personal identifiers were introduced.
- D012, D013 and D014 are respected.
- Relevant documentation links remain valid.
- Companion main and previous phase branches remain unchanged.
- Protected engine repositories remain unchanged.

Use an authorized Git identity.

Commit and push the scoped deliverables.

Independently verify that the remote branch HEAD matches the intended local commit SHA.

Do not merge, force-push, create pull requests, tag or release.

If publication or verification fails, report the blocker and stop.

## 13. Acceptance criteria

Report PASS, FAIL, UNVERIFIED or NOT APPLICABLE for:

- Phase 1 independent acceptance recorded.
- Gate 1 approval and D014 recorded.
- Versioned interchange contract implemented.
- Representative AAAIM species outputs translated.
- Representative AAAIM reaction outputs translated.
- Stable model element identities preserved.
- Nonchemical entity annotations supported.
- Candidate, qualifier and component semantics preserved.
- Missing information represented honestly.
- Review decisions separated from engine predictions.
- Model revision checks implemented.
- Focused automated tests passed.
- No native PathwayAnnotator engine or pack dependency introduced.
- No live inference performed.
- D012 and D013 preserved.
- Authorized deliverables published.
- Remote SHA independently verified.
- Protected repositories preserved.

Do not claim runtime GUI compatibility, live AAAIM integration or SBML export fidelity based on these tests.

## 14. Completion handoff

Return a concise summary containing:

- Phase 2 completion status.
- Contract version.
- Implemented adapter capabilities.
- Representative fixture coverage.
- Test command and pass/fail counts.
- Material source-output limitations.
- Changed files.
- Starting and final commit SHAs.
- Independently verified remote SHA.
- Commit-pinned links to the implementation, specification, tests and report.
- Failed or unverified acceptance criteria.
- Any deviations from this prompt.

Do not paste the complete implementation or contract specification into the conversation.

Stop after publication and verification.

Await independent review, Gate 2 approval and explicit authorization before beginning Phase 3.
