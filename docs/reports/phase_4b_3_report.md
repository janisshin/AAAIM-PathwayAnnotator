# Phase 4B.3 — Annotation provenance

**Submitted for independent source review and Project Maintainer approval. Phase 4B remains open.** This checkpoint changes GUI presentation only. It distinguishes existing model annotations from AAAIM recommendations without changing engine status, the interchange contract, or the imported SBML. [Authorization](../prompts/phase_4b_3.md) · [Phase 4B report](phase_4b_report.md)

Starting checkpoint: [`130417c8dda38d45dae80d219bd86edba45e4811`](https://github.com/janisshin/AAAIM-PathwayAnnotator/commit/130417c8dda38d45dae80d219bd86edba45e4811) on `phase/4b-live-species-annotation`.

## GUI changes

The Molecules list now includes an **Annotation source** column. The column uses the existing row layout. A header row labels Molecule, SId, Annotation source and Status. The source header and each source value carry the same explanatory tooltip: existing model means a whole-entity biological identity already present in the imported model; AAAIM means proposals currently available for review and does not mean an annotation has been applied to the model.

Details now separates **Existing model annotations** from **AAAIM recommendations**. Imported sessions state that those annotations originated from the imported SBML and that their presence is not AAAIM scientific validation. Saved-output sessions state that the annotations were already recorded on the model element. Existing identifiers, links, qualifiers, scope and component metadata remain visible.

AAAIM Details messages:

| Case | Presentation |
| --- | --- |
| Inference has not been run | Annotation has not been run. |
| Inference completed with no new candidates and no whole-entity identity | No new candidates found. |
| Inference completed with no new candidates and a whole-entity identity already present | No new candidates found. Existing model annotation retained. |
| Recommendations or alternatives currently available | Existing candidate review interface |
| Abstention, technical failure, structural exclusion, unsupported | Previous distinct explanations retained |

Overview categories, counts, filters, the five-candidate preview, review controls and navigation are unchanged.

## Annotation source derivation

Annotation source is independent of overview status.

| Existing whole-entity identity | Currently available AAAIM proposals | Annotation source |
| --- | --- | --- |
| Yes | No | Existing model |
| No | Yes | AAAIM |
| Yes | Yes | Existing model + AAAIM |
| No | No | — |

A whole-entity identity uses the existing Identified rule: biological `is`, whole-entity scope, and no component fields. Bibliographic `isDescribedBy`, model-qualified and component-only annotations do not count. Rejected proposals are not currently available. Restoring a rejected proposal makes AAAIM available again.

## Existing-only annotations

The pinned offline `S_LAC` case retains `CHEBI:24996`, overview Identified, Annotation source **Existing model**, and the Details explanation **No new candidates found. Existing model annotation retained.** The underlying engine status remains `no_candidate`, and the `original only` plus empty unmatched source rows are unchanged.

Historical saved-output lactate, which has only an `original only` row and engine status `unavailable`, uses the same user-facing source and explanation. The GUI does not claim that inference failed or that no annotation exists.

No new engine status or contract version was introduced. Presentation-layer changes were sufficient.

## Scientific semantics

The original imported SBML is not modified. AAAIM recommendations are not applied to the model. AAAIM scientific algorithms, the pinned checkout and identifiers.org URI collection were not changed. The upstream URI compatibility fix remains separately managed work. No provider call was made.

## Changed files

- `frontend/src/main.rs`
- `frontend/style.css`
- `companion/review_view.py`
- `tests/test_annotation_provenance.py`
- `tests/test_review_browser.py`
- `tests/test_pinned_species_interop.py`
- `docs/prompts/phase_4b_3.md`
- `docs/reports/phase_4b_3_report.md`
- `docs/reports/phase_4b_report.md`
- `docs/PROJECT_STATUS.md`
- `docs/ROADMAP.md`

## Automated verification

- Non-browser suite excluding the three pinned interoperability tests: **80 passed**.
- Pinned offline interoperability tests, including `S_LAC` provenance assertions: **3 passed**.
- Browser regressions, including the new Annotation source and Details test: **7 passed**.
- Offline frontend release build: **passed** with `trunk build --release --offline`.

The default Windows pytest temporary directory can still deny access. These runs used a writable `--basetemp` under `.local`.

## Known limitations

- Browser rendering of a live pinned worker result was not required for this presentation checkpoint. The pinned interoperability tests assert the `S_LAC` engine result and the Python presentation helpers. The browser test covers the saved-output historical `original only` case and imported Not-run presentation.
- Annotation source is shown on Molecules only. Reactions keep the previous row layout.
- Colon-form identifiers.org CHEBI URIs remain an upstream AAAIM collection issue and were not changed here.

## Manual GUI review

Use the already-built frontend. Start the local bridge with `python -m companion.bridge` and open `http://127.0.0.1:8765/`.

1. On the saved-output Molecules list, confirm Annotation source values: `GLC` Existing model + AAAIM, `LAC` Existing model, `TP53` AAAIM, `UNK` —.
2. Open `LAC` Details. Confirm Existing model annotations include `CHEBI:24996`, and AAAIM recommendations say no new candidates were found and the existing model annotation was retained.
3. Reject the `TP53` recommendation and confirm its source becomes —. Restore it and confirm the source returns to AAAIM.
4. Import `fixtures/synthetic_phase4a_model.xml`. Confirm `S_IN` is Existing model and Details say annotation has not been run. Confirm `S_OUT` source is —.
5. Overview counts and filters should match the previous checkpoint.

## Maintainer GUI review corrections

The corrections start from the [reviewed Phase 4B.3 checkpoint](https://github.com/janisshin/AAAIM-PathwayAnnotator/commit/879c3d20f7fa48974ed904e9befc930ffb05ff9c). Details shows the **Existing model annotations** heading, explanation and list only when the element has existing entries. The condition reads the annotation list directly. Biological, bibliographic, model-qualified and component-scoped entries remain visible, including for elements that do not count as Identified. The **AAAIM recommendations** section and its review controls stay available. Saved-output Details uses the same empty-section rule and retains manual review controls.

The **Session log** starts collapsed and displays the latest event. Events continue to accumulate while it is closed, including inference start, completion and failure. Opening the log reveals the full history. The toggle, clipboard and expanded scrolling behavior remain available.

**Verification.** The regression suite passed **90 tests** across two runs, including seven browser tests and three pinned offline interoperability tests. Browser coverage exercises populated and empty annotation sections, the recommendations path, log accumulation and history, clipboard access in both states, expanded scrolling, and collapse during inference. The offline release build passed with `trunk build --release --offline`.

For manual review, use the existing local build. Open `S_OUT` Details in the synthetic imported model and check that it shows **AAAIM recommendations** without an empty existing-annotations section. Open `S_IN` Details to see the existing ChEBI annotation. Verify that **Show log** displays the history, **Hide log** restores the latest-event summary, and **Copy log** works in either state.

Phase 4B.3 remains open for independent source review and maintainer approval.

## Final annotation results presentation

This refinement starts from the [independently source-reviewed checkpoint](https://github.com/janisshin/AAAIM-PathwayAnnotator/commit/077a02487f396370a7acd97b664cc63045eb4790). Species and reaction Details now show one **AAAIM annotation results** heading in imported and saved-output sessions. Engine-endorsed cards appear under **Recommended annotation** or **Recommended annotations**. Other preview cards appear under **Ranked alternatives**. The display omits empty subsections and explains abstention, no candidates, existing-only annotations and Not run explicitly. Other outcome explanations remain available.

Both candidate subsections share the existing preview calculation. This preserves candidate order, the five-candidate budget and the existing exception for more than five endorsed groups. The candidate cards retain their links, evidence, qualifiers, scores and review controls. Accepting an alternative leaves it in Ranked alternatives. Rejected candidates remain restorable to their original engine group. The Existing model annotations visibility rule, collapsed Session Log, Annotation source column and overview behavior carry forward.

**Verification.** The regression suite passed **91 tests** across two runs, including eight browser tests and three pinned offline interoperability tests. Browser coverage checks both Details paths, the species and reaction results, abstention, candidate-free outcomes, Accept/Reject/Restore, component grouping and the shared preview limit. `trunk build --release --offline` passed. No live inference, external provider calls or screenshots were used.

For manual review, use the existing local build. In the saved-output session, open `GLC` Details to see both candidate groups. In Reactions, open `R_UNK` Details to see the abstention explanation and ranked alternatives. Phase 4B.3 remains open for independent source review and final maintainer approval.

## Phase 4B.3 closure

Phase 4B.3 is closed. The Scientific and Technical Reviewer completed independent source review, and the Project Maintainer approved the final presentation. The 91 regression tests and offline release build reported above are Execution Agent verification. Phase 4B remains open. [Approved checkpoint](https://github.com/janisshin/AAAIM-PathwayAnnotator/commit/0f5ce1e0baad382e992b6eba02714f741475d6bf) · [Phase 4B.4A investigation](phase_4b_4a_local_inference_investigation.md)
