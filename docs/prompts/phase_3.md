# Phase 3 — GUI Review Prototype

## 1. Objective

Phase 2 and Phase 2A have passed independent scientific and technical review. The Project Maintainer has approved Gate 2 and authorized Phase 3.

Implement a minimal, functional GUI review prototype using selectively adapted PathwayAnnotator frontend components and AAAIM interchange contract 1.1.

AAAIM remains the sole computational annotation engine.

PathwayAnnotator supplies reusable presentation and annotation-curation functionality, not annotation algorithms or knowledge resources.

Follow D012, D013 and D014.

The objective is a working saved-output review interface, not a production-ready application.

## 2. Repository state and authorization

Companion repository:

`janisshin/AAAIM-PathwayAnnotator`

Accepted starting branch:

`phase/2a-contract-integrity`

Accepted starting commit:

`66a134926a0775b8442ca656f85d1891cf072a73`

Expected companion main:

`f8593c7483dbb64877b4c8c3985c979bbee340df`

Create:

`phase/3-gui-review-prototype`

Base the new branch on the accepted Phase 2A commit.

Approved provisional source pins:

PathwayAnnotator:

`f3c4448ec78f5bad22b734b076f4e37ab62bd8bd`

AAAIM:

`fdbd0ab5d23809bb59b7e0cb4b0e77323a4eec2f`

Verify starting references.

Use the previously approved isolated workspace arrangement.

Do not modify companion main, previous phase branches, existing AAAIM research workspaces or upstream repositories.

This prompt authorizes:

- Recording Phase 2A acceptance and Gate 2 approval.
- Obtaining the pinned PathwayAnnotator source in an isolated checkout.
- Selective reuse and adaptation of appropriately licensed frontend source.
- Minimum necessary frontend build setup.
- A functional saved-output review prototype.
- A narrowly scoped local Python bridge if required.
- Targeted contract corrections identified below.
- Focused testing and publication.

## 3. Execution efficiency

D012 applies to the entire phase.

Reuse the accepted Phase 0B audit, Phase 1 architecture assessment, Phase 2 implementation and Phase 2A corrections.

Do not repeat architecture or source-discovery investigations.

Inspect only the PathwayAnnotator components required for the prototype.

Reuse existing synthetic fixtures and tests.

Do not create additional biological models or annotation datasets unless an essential behavior cannot be tested using existing fixtures.

Prioritize a working end-to-end saved-output review path over visual completeness.

Do not spend substantial usage on styling refinements, speculative abstractions, broad dependency investigations or production infrastructure.

Stop when the minimum acceptance criteria are satisfied.

If the approved architecture encounters a material blocker requiring substantial additional investigation or a different frontend framework, report the blocker and request approval.

## 4. Record previous acceptance

Create:

`docs/reviews/phase_2a_review.md`

Record that the Scientific and Technical Reviewer independently verified:

- Phase 2A remote SHA.
- Accepted Phase 2 starting commit.
- One forward commit containing ten authorized files.
- Unchanged Phase 2 branch and companion main.
- Contract 1.1 compatibility decision.
- Proposal ownership, run identity and shared review validation improvements.
- Reported 34 passing tests.

Distinguish reported test execution from independent source inspection.

Record the remaining limitation:

`_assert_acceptance_bound_to_proposal()` checks annotation terms but does not fully validate qualifier, component scope and change operation.

Phase 2A was accepted for GUI prototyping, with complete assertion validation required before real annotation export.

The Project Maintainer approved Gate 2 and authorized Phase 3.

Preserve historical Phase 2 and Phase 2A reports.

## 5. Minimal frontend feasibility and build setup

Reuse the approved Rust/Leptos/WASM architecture.

Consult the Phase 1 component reuse map before extracting source.

Check only the necessary build prerequisites:

- Rust and Cargo.
- Required WASM compilation target.
- Trunk or the minimum build tooling required by the selected frontend components.

Use an existing suitable environment where possible.

Install missing essential frontend tooling only through the approved isolated or user-level environment, without unnecessary system-wide changes.

If elevated permissions, substantial downloads, environment changes or an alternative architecture are required, report the blocker and obtain approval.

Do not install the full AAAIM inference stack.

Establish a minimal frontend build that excludes:

- PathwayAnnotator native annotation engine.
- Native knowledge pack.
- Pack builder.
- Pack-dependent inference functionality.
- Analytics.
- Unnecessary online lookup services.

Inspect the resulting dependency graph sufficiently to confirm these exclusions.

Do not compile the complete original PathwayAnnotator application merely as a preliminary exercise unless a specific blocker requires it.

## 6. Selective PathwayAnnotator reuse

Reuse the existing visual language and relevant components identified in Phase 1, including where practical:

- Application shell and layout.
- Species and reaction navigation.
- Model element lists.
- Reaction equation presentation.
- Annotation detail panels.
- Candidate presentation.
- Acceptance, rejection and annotation-editing controls.

Replace native pack-dependent session behavior with a minimal provider-neutral presentation boundary consuming AAAIM interchange contract 1.1.

Do not retain native annotation inference or pack-local identifiers.

Do not unnecessarily reproduce the complete PathwayAnnotator feature set.

Before copying source or assets:

- Verify the applicable license.
- Preserve required copyright and license notices.
- Record original repository, source path and pinned revision.
- Identify substantive modifications.
- Exclude assets with unclear redistribution rights.

Do not redistribute the PathwayAnnotator knowledge pack or its datasets.

Do not imply upstream endorsement.

## 7. Saved-output prototype

Use the existing Phase 2 synthetic SBML model, model snapshot, species CSV, reaction CSV and reaction evidence JSONL.

Use the existing Python adapter to produce the interchange document.

The frontend must consume actual contract output, not an independently hardcoded imitation of it.

A minimal local Python bridge is permitted if necessary to load the contract and validate review actions.

If used, keep it:

- Loopback-only.
- Same-origin where practical.
- Limited to saved synthetic results and review operations.
- Free of live annotation endpoints.
- Free of external provider credentials.
- Free of unrestricted filesystem access.

Do not implement the full Phase 4 service architecture.

Prefer the smallest working communication mechanism consistent with D014.

### Required interface behavior

A. Model overview

Display the loaded model identity and clearly indicate that the prototype uses synthetic saved results.

B. Species navigation

Provide a selectable species list and a detail view showing:

- Display name and SBML SId.
- Entity classification.
- Existing annotations.
- AAAIM recommendations.
- Alternative candidates.
- Qualifiers and component relationships.
- Available scores and provenance.

Support chemicals, proteins, genes and complexes.

C. Reaction navigation

Provide a selectable reaction list and a detail view showing:

- Display name and SBML SId.
- Reaction participants and available stoichiometry.
- Reaction equation or equivalent readable representation.
- Selected recommendation.
- Alternative candidates.
- Available retrieval evidence and provenance.

D. Result status

Clearly distinguish:

- Recommendation available.
- Abstention.
- No candidate.
- Structural exclusion.
- Technical failure.
- Unavailable result.

Do not present an abstention or structural exclusion as a successful annotation.

Do not invent missing scores or evidence.

Keep retrieval scores distinct from provider confidence.

E. Annotation review

Provide functional controls for:

- Accepting an engine recommendation.
- Rejecting an engine recommendation.
- Reviewing and accepting an alternative candidate.
- Manually adding, removing or replacing a proposed annotation.
- Displaying current review state.

Use stable model, element, revision, run and proposal identity.

Do not mutate the original engine recommendations.

Do not silently modify existing model annotations.

Keep review decisions separate from the underlying annotation predictions.

Review state must remain available while navigating between elements during the active prototype session.

Persistent storage across application restarts is not required.

## 8. Complete assertion validation

Resolve the targeted limitation identified during Phase 2A review as part of implementing the acceptance controls.

Engine-derived acceptance must be constructed from the referenced authoritative proposal rather than trusting an independently supplied annotation payload.

Validate the complete scientifically meaningful assertion, including where applicable:

- Database namespace.
- Accession or annotation term.
- Biological qualifier.
- Whole-entity versus component scope.
- Component identity.
- Permitted change operation.

Acceptance must not authorize unrelated annotation removal or replacement.

Rejection must not authorize any model annotation change.

Manual edits must remain explicit, separately identified user decisions.

Use the existing contract validation functions wherever practical.

Ensure recording and deserialization enforce consistent semantics.

An imported or stale decision must not bypass these protections.

Normalize or reject missing or invalid review-status fields consistently; do not treat unvalidated decisions as current authorization.

Make only the contract changes necessary to support safe prototype review actions.

Document any compatibility change and increment the contract version if required.

Do not introduce a migration framework.

Do not implement actual SBML annotation application or export.

## 9. Focused testing

Reuse the existing contract tests and synthetic fixtures.

Add targeted tests covering:

- Complete assertion validation.
- Rejection of unauthorized qualifier or component changes.
- Rejection of unauthorized removal or replacement through engine acceptance.
- Correct proposal-derived acceptance.
- Continued support for explicit manual edits.
- Stale or mismatched review identity.
- Preservation of engine recommendations and existing annotations.

Run the existing contract suite plus the directly relevant new tests.

Build the adapted frontend.

Perform a minimal runtime smoke test demonstrating:

1. The prototype opens successfully.
2. Saved AAAIM contract results load.
3. Species and reaction navigation works.
4. Chemical and nonchemical annotations display correctly.
5. Complex components remain distinguishable.
6. Recommendations and alternatives display correctly.
7. Result statuses remain distinguishable.
8. Acceptance, rejection and manual editing controls function.
9. Review state remains available during navigation.
10. Original recommendations and existing annotations remain unchanged.
11. No native PathwayAnnotator engine or pack is required.

Use an existing browser or lightweight test mechanism where practical.

Do not introduce a comprehensive browser automation framework solely for this phase.

Capture a small number of representative screenshots using synthetic data to demonstrate the implemented interface.

Prefer two or three screenshots covering species review, reaction review and a nonchemical or component-level example.

If runtime interaction cannot be verified, report it as UNVERIFIED rather than inferring success from compilation.

## 10. Documentation

Create:

- `docs/reviews/phase_2a_review.md`
- `docs/prompts/phase_3.md`
- `docs/reports/phase_3_report.md`

Update:

- `docs/PROJECT_STATUS.md`
- `docs/ROADMAP.md`
- `docs/interchange_contract.md`, only if required by contract corrections.
- `README.md`, with concise prototype launch instructions.

Increment the roadmap to v1.4 without changing the approved future phase objectives.

Include a concise source attribution and licensing inventory for reused frontend components.

Document:

- Build prerequisites.
- Exact build and launch commands.
- Reused and modified PathwayAnnotator components.
- Excluded native dependencies.
- Contract version.
- Prototype capabilities and limitations.
- Test and smoke-test results.
- Outstanding Phase 4 considerations.

Keep documentation consolidated and proportionate.

Record Phase 3 as completed or partially completed, awaiting independent review and Gate 3 approval.

Do not record Gate 3 approval.

## 11. Authorized implementation scope

Use the existing repository organization:

- `frontend/` — minimal adapted Rust/Leptos/WASM frontend.
- `companion/` — necessary saved-output bridge and targeted contract corrections.
- `fixtures/` — existing synthetic fixtures and directly necessary updates.
- `tests/` — focused regression tests.
- `docs/` — authorized documentation and representative synthetic screenshots.

Include required source attribution and license notices.

Choose the smallest practical file structure.

Do not copy the complete upstream repository into the companion repository.

Exclude generated build directories, downloaded dependencies, toolchains, caches, model weights, knowledge packs and private data from publication.

Include dependency manifests and appropriate lockfiles required to reproduce the build.

## 12. Explicitly excluded work

Do not:

- Run AAAIM inference.
- Run PathwayAnnotator inference.
- Reopen comparative benchmarking.
- Download annotation models or knowledge packs.
- Implement live annotation jobs.
- Implement provider credential management.
- Implement full model-import infrastructure.
- Implement actual SBML annotation application or export.
- Implement persistent databases.
- Implement production authentication.
- Implement multi-user or remote deployment.
- Implement advanced visualization or unrelated PathwayAnnotator features.
- Perform extensive cross-platform validation.
- Finalize packaging or release.
- Modify protected engine repositories.
- Begin Phase 4.

A working synthetic saved-output review prototype is sufficient.

## 13. Publication and verification

Publish authorized deliverables to:

`phase/3-gui-review-prototype`

Use explicitly scoped staging and an authorized Git identity.

Verify:

- Only authorized files changed.
- Frontend build succeeds, or the exact blocker is documented.
- Focused tests pass.
- Runtime smoke-test results are reported accurately.
- Reused source has appropriate attribution and licensing.
- No native annotation engine or knowledge pack dependency was introduced.
- No restricted data, credentials or unnecessary personal identifiers were included.
- Companion main and previous phase branches remain unchanged.
- Protected engine repositories remain unchanged.

Commit and push the scoped deliverables.

Independently verify that remote branch HEAD matches the intended local commit SHA.

Do not merge, force-push, create pull requests, tag or release.

If publication or verification fails, report the blocker and stop.

## 14. Acceptance criteria

Report PASS, FAIL, UNVERIFIED or NOT APPLICABLE for:

- Phase 2A acceptance and Gate 2 approval recorded.
- Selective PathwayAnnotator frontend reuse implemented.
- Source attribution and licensing preserved.
- Native annotation engine and knowledge pack excluded.
- Frontend build successful.
- Saved AAAIM interchange results loaded.
- Species and reaction navigation functional.
- Chemical and nonchemical annotations represented.
- Complex component relationships preserved.
- Recommendations and alternatives displayed.
- Result statuses and evidence displayed faithfully.
- Acceptance, rejection and manual editing functional.
- Complete engine-derived assertion validation implemented.
- Review state separated from engine predictions.
- Existing model annotations preserved.
- Focused automated tests passed.
- Runtime smoke test completed.
- Representative screenshots captured.
- D012, D013 and D014 preserved.
- Authorized deliverables published.
- Remote SHA independently verified.
- Protected repositories preserved.
- No unauthorized Phase 4 work performed.

Do not claim live AAAIM integration or SBML export fidelity.

## 15. Completion handoff

Return a concise summary containing:

- Phase 3 completion status.
- Implemented interface capabilities.
- Reused PathwayAnnotator components.
- Contract version.
- Build and launch commands.
- Automated test results.
- Runtime smoke-test results.
- Commit-pinned screenshot links.
- Material limitations or blockers.
- Changed files.
- Starting and final commit SHAs.
- Independently verified remote SHA.
- Commit-pinned links to implementation and report.
- Failed or unverified acceptance criteria.
- Any deviations from this prompt.

Do not paste the complete implementation into the conversation.

Stop after publication and verification.

Await independent review, Gate 3 approval and explicit authorization before beginning Phase 4.
