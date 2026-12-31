# Phase 4A — Local model import and session management

**Submitted for manual review and independent verification.** The checkpoint starts from the published [Gate 3 closure](https://github.com/janisshin/AAAIM-PathwayAnnotator/commit/6d38d5c0e8d4091acfefa75d5ed23d5d5046d520). It implements the first step of the approved Phase 4 sequence. [Authorization](../prompts/phase_4a.md) · [Roadmap](../ROADMAP.md#phase-4--live-aaaim-integration)

## Import and model display

**Open model** sends the selected file bytes to the Python bridge on the existing loopback origin. libSBML parses and checks UTF-8 SBML Level 3 Core, Versions 1 and 2. The bridge keeps the exact source bytes in memory and fingerprints them with SHA-256. Its read-only projection contains SBML SIds, names, compartments, reaction reversibility, participant roles and fixed stoichiometry, and existing CVTerm qualifiers and resource URIs. The element key uses the model identifier, source fingerprint, element kind and SId. Files with no model-level SId receive a fingerprint-derived display identity.

The importer rejects malformed documents, SBML Levels 1–2, Level 3 extension packages, unsupported encodings, XML document types or entity declarations, and dynamic or unspecified stoichiometry. It accepts a maximum of 4 MiB. Kinetics, mathematical rules, model-level metadata and other annotation XML remain in the original bytes. The view projects supported element CVTerms, with an import notice for nested CVTerms or annotation XML with no projected CVTerms. The browser only renders HTTP(S) resource URIs as links. Antimony is deferred.

Imported entities without an eligible existing identity assertion appear as **Not run**. **Identified** counts qualifying assertions already on the model, and Details indicates that AAAIM has not run. The imported view exposes no annotation mutation, inference or export controls. Existing saved-output review semantics and the five-candidate preview are retained.

## Sessions and interchange

The bridge owns a single active session. It starts in saved-output mode and gives each model replacement a new session ID. Within a bridge lifetime, one monotonic snapshot number orders both review decisions and model replacements. Review requests cite the active session. Imports cite both the session and the snapshot, including the review ledger shown when the user confirmed replacement. The bridge checks both again after parsing and publishes the new session only on success. Invalid input or stale requests leave the prior session intact. If the displayed ledger contains review activity, the browser asks for confirmation before replacing it.

The frontend applies only newer snapshots from the current bridge instance. Delayed responses from older sessions cannot overwrite an opened model. On a bridge restart or another tab replacing the model, a stale action receives a reload instruction. State is in memory and each tab updates through its own requests. Reloading the current bridge displays its current session; restarting it returns to the saved-output fixture. The server checks the loopback Host and same-origin POSTs, accepts file bytes without a client path, and enforces upload and review request limits.

Interchange contract **1.2 is unchanged** for saved analysis results. The transport adds session metadata outside the saved contract. An unevaluated import uses the same model element shapes in a bridge projection. It omits contract and run identifiers and has no engine outcomes. Model bytes remain separate from the projection, engine data and review records.

## Verification

Python 3.12 with the locally installed libSBML **5.20.5** was used for implementation verification. The default Python 3.15 installation did not have libSBML. No dependency was installed for this checkpoint.

- **59 passed, 0 failed**, including three Chromium browser tests. The suite covers valid and rejected imports, exact source bytes and hash, stable identities, participant roles and stoichiometry, stale requests across model sessions and a simulated restart, and the Phase 3 contract and review regressions.
- The importer browser test opens the synthetic SBML file, verifies source counts, an annotation link, the reversible equation, participant navigation and the Not run filter, and checks that cancellation and a failed import preserve the current session. It releases an older saved-review response after import and verifies that the new model remains displayed. It then opens another version of the model with the same SIds and confirms the new projection and empty review ledger.
- `trunk build --release --offline` passed with locally cached WebAssembly tools. The screenshot smoke used the rebuilt frontend in headless Edge and the existing Python bridge.

Reproduce after building the frontend with `py -3.12 -m pytest -p no:cacheprovider tests/test_model_import.py tests/test_bridge.py tests/test_interchange_contract.py tests/test_review_view.py tests/test_review_browser.py -q`. Browser tests use Playwright Chromium. Set `AAAIM_TEST_BROWSER` to use an existing Chromium-based executable.

Manual review starts with the [README launch instructions](../../README.md#local-model-review-prototype). Open [the synthetic SBML fixture](../../fixtures/synthetic_phase4a_model.xml). The Molecules overview shows **1 of 3 identified** and **2 Not run**. The Reactions overview shows **1 Not run**. Open substrate Details to see the existing ChEBI reference, then select the **2.5 Synthetic substrate** chip from the reversible reaction and navigate to the molecule. Replacing a reviewed saved session prompts before discarding its decisions. [Imported molecules and annotation details](phase_4a_screenshots/imported-molecules.png) · [Imported reaction and participant navigation](phase_4a_screenshots/imported-reaction.png)

## Changed files and limits

- Python import and session handling in `companion/model_import.py` and `companion/bridge.py`.
- Existing frontend integration in `frontend/src/main.rs`, `frontend/Cargo.toml` and `frontend/style.css`.
- Synthetic SBML fixture and focused model, bridge and browser tests in `fixtures/` and `tests/`.
- Launch and status documentation, the archived Phase 4A authorization, this report and two screenshots.

No scope deviations or publication blockers were identified. SBML support is bounded by the input restrictions above. The checkpoint provides no persistent session storage. Manual and independent approval remain pending. Live species annotation, annotation application, undo/redo, reaction inference and safe export are later checkpoints.

## Identification-count correction

Count an element once when it has an existing exact biological identity assertion with a nonempty identifier or resource URI, explicit whole-entity scope, and no component fields. For imported SBML this means `bqbiol:is`. In saved contract 1.2 data, the legacy untyped `is` represents the biological qualifier. An explicitly model-qualified `is`, missing qualifiers, `isVersionOf`, bibliographic `isDescribedBy`, provenance relationships and component assertions remain visible in Details and do not contribute to the count. Labels and links that say **Identified as** use a qualifying assertion even when other CVTerms appear first.

This is coverage of asserted model identities. It does not validate the accession, resolve contradictory assertions or confer AAAIM identity support. The rule uses the contract’s qualifier and component fields and follows the grounded species-evidence treatment of existing exact, whole-species SBML assertions. AAAIM’s reaction-retrieval compound namespace rules remain specific to retrieval. Model CVTerms, resource URIs and component relationships remain in the projection. [Interchange contract 1.2](../interchange_contract.md#existing-annotations) · [Pinned AAAIM species-evidence contract](https://github.com/sys-bio/AAAIM/blob/fdbd0ab5d23809bb59b7e0cb4b0e77323a4eec2f/docs/reaction_species_contract.md#L4-L37)

**Correction verification:** The offline release build passed and the same test command above passed **69 tests**, including four browser tests. The unchanged SBML fixture still reports **1 of 3 molecules identified**. The mixed-assertion browser test verifies that non-identity biological, model-qualified and component-only assertions stay visible in Details without contributing to the count. It also checks the Identified filter, the list label and the reaction participant link. Phase 4A awaits independent verification of this correction.

## Session log GUI revision

The Project Maintainer approved a collapsible Session log directly beneath the toolbar, above the annotation overview. It opens expanded. **Hide log** keeps a compact latest-event summary. **Show log** restores the scrollable history, and **Copy log** copies chronological plain text with local timestamps and severity labels. The expanded view follows new entries while it is at the bottom and preserves the scroll position while the user reads earlier entries. Incoming events leave a collapsed panel closed.

The frontend’s `SessionLog` interface appends application events to browser memory across model replacements. It records initialization, successful imports and replacements, failed imports, saved-output review actions and session warnings. Review actions are taken from newly applied authoritative ledger entries so overlapping responses produce one message per recorded action in ledger order. The existing snapshot guard prevents replies from earlier model sessions from adding misleading success messages. Import diagnostics report safe reasons, including the libSBML error code and line for validation failures. The log does not store filenames, model bytes, raw diagnostics, credentials or request payloads. The interchange contract remains 1.2.

**Manual review.** Launch the [local prototype](../../README.md#local-model-review-prototype). Verify that the log opens above the overview, then open [the synthetic SBML fixture](../../fixtures/synthetic_phase4a_model.xml). Hide the log and try an invalid file. The summary should show the failure while the panel remains collapsed and the current model stays available. Show the log and check that earlier entries remain. Use Copy log and paste into a text editor to check timestamped severity lines.

Automated browser tests verify functional behavior. The Project Maintainer performs manual visual inspection. Generate, inspect or commit screenshots only when the Project Maintainer or Scientific and Technical Reviewer explicitly requests them. The session-log screenshots are excluded from this checkpoint.

**Verification:** The offline release build passed. The existing test command above passed **70 tests**, including five browser tests. Browser coverage includes placement and toggle state, chronological history, import success and failure, per-user scroll behavior, real clipboard text, warning on session invalidation, and rejection of stale response messages. The synthetic SBML fixture still shows **1 of 3 molecules identified**. Navigation and saved-output review regressions passed.

History is local to the browser tab and resets on reload. The clipboard requires browser support and permission. The checkpoint adds no inference events, and Phase 4A remains open for manual approval and independent source review.

## Phase 4A closure

Phase 4A is closed. The Project Maintainer completed manual GUI inspection and approved the checkpoint. The Scientific and Technical Reviewer independently accepted the published implementation at source level. The Execution Agent previously reported 70 automated tests, five of them browser tests, and a successful offline release build. Those results are local execution evidence. The published Phase 4A branch head was verified against the approved commit before recording closure. [Accepted checkpoint](https://github.com/janisshin/AAAIM-PathwayAnnotator/commit/e9acdc86dae52b41a0230224ed90bb2677b07f16)
