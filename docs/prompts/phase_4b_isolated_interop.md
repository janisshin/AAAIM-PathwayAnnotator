# Phase 4B — Authorized isolated AAAIM integration environment

Continue from `phase/4b-live-species-annotation` at `c2a2ff216d1f0d4e4651a5b1c5e7d8b46d758cfb`.

The Scientific and Technical Reviewer has accepted the documentation checkpoint. The Project Maintainer authorizes the following narrowly scoped environment setup and offline integration verification.

## 1. Create the isolated pinned checkout

Create a new independent checkout of `sys-bio/AAAIM` at:

`fdbd0ab5d23809bb59b7e0cb4b0e77323a4eec2f`

Place it outside the existing protected AAAIM worktrees and outside the companion repository.

Use a descriptive, dedicated directory name. Do not alter, reset, clean, prune, retarget or modify the existing upstream/fork checkouts or worktrees.

Retrieve only what is required to establish the exact pin. Avoid a full-history clone if a narrower fetch will suffice. Do not use nearby unpinned sources as substitutes.

Verify the exact commit SHA and the integrity of tracked `core`, `utils`, and required `data` files.

## 2. Isolate Python dependencies

Create a dedicated Python 3.12 virtual environment for this integration, separate from existing project environments.

Determine which declared pinned dependencies are genuinely required.

Install only missing compatible packages needed for importing and running the pinned species pipeline. Currently identified missing packages include `openpyxl` and `lxml`.

Do not upgrade unrelated packages, change global Python installations or modify existing environments.

If an installation requires a large additional dependency set or encounters a version conflict, document the blocker and stop rather than changing the scientific implementation.

## 3. Check reference resources

Verify that the pinned checkout contains the required direct-search reference dictionaries for ChEBI, NCBI Gene and UniProt.

Do not download new external reference datasets unless the tracked pin is demonstrably insufficient and additional authorization is obtained.

Configure `AAAIM_CHECKOUT` for the isolated integration environment.

## 4. Perform offline real-AAAIM interoperability verification

Use the actual pinned `core.annotate_model` implementation, not the synthetic replacement module.

First verify runtime imports and entry-point compatibility.

Then run a deterministic, small offline integration test using a synthetic SBML model and mocked provider responses.

Block network access and all external provider calls.

Test the complete path through:

- Worker launch and pinned AAAIM import.
- Species-only annotation.
- AAAIM output generation.
- Existing interchange translation.
- Species review display and statuses.
- Preservation of original SBML.
- Legitimate no-candidate, existing-only, component recommendation and provider-failure cases where feasible.

Do not silently change AAAIM scientific defaults or substitute different model/provider behavior.

If mocking the pinned implementation would require significant modifications or brittle monkeypatching, stop and report the specific limitation rather than inventing a passing test.

## 5. Report and publication

Record the exact checkout path, commit verification, isolated environment details, dependency versions, reference-resource checks, test results, and any blockers in `docs/reports/phase_4b_report.md`.

Do not include secrets, raw model-derived prompts or sensitive provider data.

Only make code changes if a demonstrated interoperability defect requires a focused correction.

Commit and push any documentation, tests or corrections produced, even if a blocker remains. Verify the new remote SHA.

Do not generate screenshots, make paid API calls, start Phase 4C, merge into main or close Phase 4B.

Stop for independent review.

If a test cannot be completed, report it explicitly as unverified rather than passing.
