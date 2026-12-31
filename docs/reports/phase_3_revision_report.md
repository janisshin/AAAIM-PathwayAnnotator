# Phase 3 GUI revision report

[Phase 3 report](phase_3_report.md) · [Roadmap v1.7](../ROADMAP.md) · [Contract](../interchange_contract.md) · [Project status](../PROJECT_STATUS.md)

## 1. Summary

This revised saved-output prototype restores PathwayAnnotator review patterns for AAAIM results. It displays saved results and records review decisions separately from the model. The Project Maintainer approved the interface in manual review. Technical findings and gate status appear in sections 9 and 10.

The original PathwayAnnotator interface is treated as the reference implementation. Remaining departures are listed in section 7.

## 2. Counting rules

These rules were defined before the overview bars were implemented. They are encoded in `companion/review_view.py` and mirrored by the frontend.

**Existing annotations.** If `existing_annotations` is non-empty, the element is **Identified**. That count describes annotations already present on the model snapshot.

**Review decisions versus applied annotations.** Accepting a recommendation records a review decision. It does not mark the element Identified, because this prototype does not apply annotations to the model. Manual edits likewise remain review records.

**AAAIM outcome mapping**, used only when the element is not Identified:

| Engine status | Overview category |
| --- | --- |
| `recommendation_available` with remaining non-rejected candidates | Suggested |
| `recommendation_available` after every candidate is rejected | No candidate |
| `abstention` | Abstained, even if ranked alternatives remain |
| `no_candidate` | No candidate |
| `structural_exclusion` | Excluded |
| `technical_failure`, `unavailable`, `unsupported` | Error |

Technical failure, unavailable results and unsupported statuses stay distinct in the element data and Details text. The overview groups them as Error.

**Mutually exclusive categories.** Each molecule or reaction contributes to exactly one of: Identified, Suggested, Abstained, No candidate, Excluded, Error.

**Review updates.** Rejecting the last remaining recommendation or alternative of a Suggested element moves it to No candidate and updates the progress bars. Restore records `unreviewed` for that `proposal_id` and returns the element to Suggested. Accept does not increase Identified.

**Filters.** All shows every element. Identified shows elements that already have model annotations. To review shows Suggested elements and Abstained elements that still have ranked alternatives. No suggestion shows elements that are not Identified and have no remaining displayable candidates.

PathwayAnnotator high/likely/uncertain thresholds are not used. Retrieval scores and provider confidence are not mapped onto those levels. Bulk high-confidence acceptance is not implemented.

## 3. Candidate display limit

The five-candidate limit is a GUI presentation rule only.

- At most five candidate groups are shown for a molecule or reaction, except when non-rejected recommendation groups alone exceed five. Those recommendation groups are all kept so complex component assertions are not split, and alternatives are then omitted from the limited display.
- If AAAIM supplied a primary recommendation, every non-rejected recommendation group is shown first, including a recommendation that is not among the first five retrieval alternatives.
- Remaining slots are filled with non-rejected alternatives in existing order.
- If AAAIM abstained, up to five ranked alternatives are shown and none is marked as an engine-endorsed recommendation.
- Complete candidate identities, component groups, evidence and provenance remain in the interchange document.

Automated tests cover the primary-outside-first-five case and abstention without endorsement.

## 4. Names, links and reaction labels

Supplied human-readable labels are shown prominently. Database accessions remain visible. Identifiers.org links are constructed only for supported namespaces: CHEBI, UniProt, NCBI Gene, KEGG reaction or compound, GO, Rhea and PubMed. Existing annotations use a supplied `resource_uri` when present. Unknown namespaces are not given invented URLs. Missing labels are not fabricated, and no live database lookup is performed.

Reaction recommendations and alternatives now receive an optional `label` copied from evidence associated with the exact KEGG identifier. Contract version remains `1.2`. The field is additive and optional.

When a snapshot annotation and a saved AAAIM row describe the same existing term, a missing snapshot label or URI may be filled from the saved row. That copies supplied values; it does not look up a database.

## 5. Restored interface

The prototype now uses Molecules and Reactions tabs, All / To review / Identified / No suggestion filters, original list-row layout, inline Accept/Reject, Restore for rejected suggestions, interactive reaction chips, molecule navigation from a reaction, Help, About, and introductory instructions.

Details restore the Annotation editor heading, qualifier menu, existing terms, Add/Remove, and a single Suggestions list. Evidence and comments are attached to the corresponding candidate. The standalone Provenance heading was removed; provenance remains in the interchange data. AAAIM entity classifications, complex components, retrieval scores and provider confidence remain available without dominating the row.

## 6. Verification

Automated tests: `py -3.12 -m pytest tests/test_review_view.py tests/test_interchange_contract.py tests/test_bridge.py -q` → 49 passed.

Frontend release build: `trunk build --release` succeeded.

Runtime smoke testing on `http://127.0.0.1:8765/` confirmed:

- Overview counts for the synthetic fixtures: Molecules identified 2, suggested 3, abstained 1, no candidate 1; Reactions suggested 1, abstained 1, excluded 1, error 1.
- Rejecting TP53 changed suggested 3 → 2 and no candidate 1 → 2. Restore reversed those counts.
- Accepting TP53 recorded a review decision and left identified at 2 and suggested at 3. TP53 existing annotations remained empty. GLC existing annotations remained `CHEBI:17234` and `CHEBI:4167`.
- Recommendation and existing-annotation names appeared with identifiers.org links, including `https://identifiers.org/kegg.reaction:R00299`.
- Reaction chips opened a molecule card; Show in Molecules list opened GLC and Back to reaction returned to hexokinase.
- R_UNK abstention showed ranked alternatives without an AAAIM recommendation badge.
- After review, R_HEX still had its selected recommendation, alternative `R_HEX:reaction:evidence:E02` and two evidence records. CPLX still had both component recommendation groups.

The five-candidate limit, including a primary recommendation outside the first five alternatives, is covered by automated tests because the synthetic fixtures contain fewer than five candidates per element.

## 7. Side-by-side comparison and remaining deviations

Original PathwayAnnotator screenshots were taken from the public demo at `https://sys-bio.github.io/PathwayAnnotator/` using the glycolysis example. The companion repository still does not redistribute `kpack.bin`. Revised prototype screenshots use the synthetic saved-output fixtures, so the models differ. The comparison is of interface structure, not annotation content.

| View | Original PathwayAnnotator | Revised prototype |
| --- | --- | --- |
| Overview | [original-pa-overview.png](phase_3_revision_screenshots/original-pa-overview.png) | [revised-prototype-overview.png](phase_3_revision_screenshots/revised-prototype-overview.png) |
| Details | [original-pa-glucose-details.png](phase_3_revision_screenshots/original-pa-glucose-details.png) | [revised-prototype-details.png](phase_3_revision_screenshots/revised-prototype-details.png) |
| Reactions | [original-pa-reactions.png](phase_3_revision_screenshots/original-pa-reactions.png) | [revised-prototype-reactions.png](phase_3_revision_screenshots/revised-prototype-reactions.png) |

The capture viewport was narrow, so some screenshots crop the right-hand side of rows. Runtime snapshots confirmed the hidden controls and labels.

Remaining deviations and justifications:

| Departure | Justification |
| --- | --- |
| Overview categories are Identified / Suggested / Abstained / No candidate / Excluded / Error | AAAIM outcomes are not PathwayAnnotator confidence levels. |
| No Accept all high-confidence suggestions | No approved AAAIM eligibility policy. The action is on the roadmap. |
| Compartments and Model tabs omitted | Deferred; listed on the roadmap. |
| Open model, Save annotated SBML, Undo/Redo omitted | Deferred; this prototype does not mutate or export SBML. |
| Online database search omitted | Live search is outside the current revision cycle. |
| Knowledge-pack start page omitted | The prototype loads saved interchange fixtures. |
| Shortcuts, BioModels, analytics omitted | Outside currently approved scope, except analytics which remains excluded. |
| SBO editing and SBML id rename omitted | These mutate the model. |
| Qualifier menus on existing terms are display-only | Changing a model qualifier would mutate the model. Add records a review edit. |
| Accept records a review decision and does not mark the model Identified | Annotations are not applied in this prototype. |
| AAAIM-specific notices, entity classification and component fields | Required to present AAAIM results faithfully. |
| Standalone Provenance heading removed | Provenance data is retained in the interchange document. |

## 8. Interchange contract

Contract version remains `1.2`.

Additive changes:

- Optional `label` on reaction recommendation and alternative groups, and on their annotation rows, copied from matching evidence names.
- Restore is represented by a later `unreviewed` decision that cites the rejected `proposal_id`.
- Existing-annotation merge may copy a supplied label or URI onto a duplicate snapshot term.

Compatibility: readers that ignore unknown optional fields continue to accept `1.2` documents. No required field was added. Documents without reaction labels remain valid.

## 9. Status

The Project Maintainer completed manual review, approved the revised design, and granted manual Gate 3 approval. Gate 3 subsequently closed after the independent source review recorded below.

## 10. Independent technical review

Reviewed the revised working tree based on `de315451939df6c46291470701e40c0c2397fb18`. Reran `py -3.12 -m pytest tests/test_review_view.py tests/test_interchange_contract.py tests/test_bridge.py -q` using the installed Python 3.12 executable. Result **49 passed, 0 failed**. Pytest could not write its optional cache. `trunk build --release --offline` passed with the existing wasm-bindgen and wasm-opt binaries on PATH. Tested the rebuilt frontend in headless Edge against a fresh loopback bridge using the synthetic fixtures. The findings below describe the original published revision. [Original checkpoint](https://github.com/janisshin/AAAIM-PathwayAnnotator/commit/e8c52231b462158eb39910f54691a1e4e756b087).

| Severity | Finding | Gate disposition |
| --- | --- | --- |
| High | Overlapping review requests can leave the GUI displaying an older review state. Reject TP53, let the bridge record it while delaying its browser response, then reject P53 and deliver that response first. The bridge records both rejections. When the earlier response arrives last, the GUI reports **2 Suggested** instead of **1**, and displays P53 as though its rejection had not been recorded. The frontend assigns each returned document in completion order in [`post_review`](../../frontend/src/main.rs). | **Blocker.** Apply review responses in authoritative order and verify that overlapping review actions leave the overview, row and Details synchronized with the latest ledger. |
| Low | The five-group presentation rule has a documented exception for more than five engine-endorsed groups, preserving each component assertion. The limit notice still says “a maximum of five” when the exception applies and hidden alternatives remain. The Python rule tests cover the normal limit and selection order. The Rust frontend mirrors those rules and retains the full contract. | Nonblocking. Clarify the notice and exercise the exception in a frontend regression test when the display is next revised. |
| Deferred | Applying annotations, updating counts from the working model, distinguishing applied from saved state, guarded export, and undo/redo require model mutation and saving. Live AAAIM integration remains a later phase. | Covered in the [roadmap](../ROADMAP.md#save-annotated-model). |

Sequential browser checks passed for mutually exclusive overview counts and filters, Accept/Reject/Restore, and manual Add/Remove as review records. Acceptance left Identified at 2 of 7. The selected reaction’s evidence label linked to the exact KEGG identifier, and the complex displayed both component groups. Contract 1.2 and all engine results and existing model annotations remained unchanged across the actions. The contract tests cover complete assertion validation and stale decisions. The display tests verify that limiting visible candidates leaves the complete source candidate list intact.

## 11. Corrective checkpoint

The browser previously replaced its entire document on every successful review response, in arrival order. Review requests are concurrent, so an earlier server snapshot can arrive after a later one. The UI now uses the length of the append-only review ledger to order full snapshots within the current session. It adopts only a snapshot newer than the one displayed. The bridge serializes each review append and captures its response under the same lock, so concurrent handlers cannot overwrite another append. The interchange contract remains 1.2. [Frontend](../../frontend/src/main.rs) · [Bridge](../../companion/bridge.py)

The Suggestions notice now reports how many further candidates are outside the preview. The browser test supplies six recommended component groups and an alternative, verifies that all six groups remain visible, and checks that the notice reports one additional candidate.

The deterministic race regression holds the first response until the browser displays the second. The test failed on the original checkpoint with **2 Suggested** after the stale response, even though the bridge held both rejections. On the corrective checkpoint the overview stays at **1 Suggested**, both rejected elements move to the expected filter and row state, Details shows the rejection, and Restore updates those views together. Sequential browser smoke also passed for Accept, Reject, Restore, manual Add and Remove, matched evidence labels and links, and complex components. Identified counts, original engine results and existing annotations stayed unchanged. [Browser tests](../../tests/test_review_browser.py)

- **51 passed, 0 failed**, including two browser tests. Run `py -3.12 -m pytest -p no:cacheprovider tests/test_review_view.py tests/test_interchange_contract.py tests/test_bridge.py tests/test_review_browser.py -q` after building the frontend. Browser tests use Playwright Chromium. Set `AAAIM_TEST_BROWSER` to use an existing Chromium-based executable, as this verification did with Edge.
- **Release build passed** with `trunk build --release --offline` and the cached wasm-bindgen and wasm-opt binaries.

The prototype keeps its ledger in memory. Reload the GUI after restarting the bridge. Separate open tabs receive updates through their requests. Live inference, working-model annotation application, guarded saving and undo/redo remain deferred.

## 12. Gate 3 closure

**Gate 3 is closed.** The Project Maintainer granted manual approval of the revised GUI. The Scientific and Technical Reviewer independently reviewed the published correction at source level. The corrective checkpoint branch head was verified as `05ff7d6c0b936aa0762526748c235301ca9e40d0` before this closure record. The 51 automated tests, release build and browser checks in section 11 were previously reported by the Execution Agent. The independent review was source-level. [Reviewed corrective checkpoint](https://github.com/janisshin/AAAIM-PathwayAnnotator/commit/05ff7d6c0b936aa0762526748c235301ca9e40d0)
