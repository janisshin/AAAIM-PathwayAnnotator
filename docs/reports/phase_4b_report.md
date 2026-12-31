# Phase 4B — Live species annotation

**Phase 4B remains open.** The isolated offline pinned AAAIM interoperability checkpoint was accepted for continued Phase 4B work. Phase 4B.3 annotation provenance is the current submitted checkpoint. Remaining Phase 4B work is 4B.4 local LLM integration, 4B.5 end-to-end local inference verification, and Gate 4B maintainer approval and closure. The upstream identifiers.org URI compatibility fix is separately managed. Live provider inference remains unauthorized. [Authorization](../prompts/phase_4b.md) · [Isolated interoperability authorization](../prompts/phase_4b_isolated_interop.md) · [Phase 4B.3](phase_4b_3_report.md) · [Phase 4A closure](https://github.com/janisshin/AAAIM-PathwayAnnotator/commit/d91e186019b9ff19d80ed3ec73f44bc804c1af3c)

The implementation remains at [`ed5576383378dd143f80d8f1ed7c7749612ebd33`](https://github.com/janisshin/AAAIM-PathwayAnnotator/commit/ed5576383378dd143f80d8f1ed7c7749612ebd33) on `phase/4b-live-species-annotation`. The previous verification checkpoint at [`c2a2ff216d1f0d4e4651a5b1c5e7d8b46d758cfb`](https://github.com/janisshin/AAAIM-PathwayAnnotator/commit/c2a2ff216d1f0d4e4651a5b1c5e7d8b46d758cfb) recorded that no pin checkout was available. This checkpoint adds a synthetic fixture and offline interoperability tests. No worker, adapter or frontend code was changed.

## AAAIM entry point and configuration

The worker calls the public `core.annotate_model(model_file, **kwargs)` entry point and reads `AnnotationResult.species_recommendations_df`. The call selects `annotate="species"`, `method="direct"`, `entity_type="auto"` and the supported ChEBI, NCBI Gene and UniProt databases. Other scientific options retain the pinned workflow's defaults. The bridge does not interpret a historical empty-frame/error return as a successful no-candidate result. When the pinned workflow reports a primary acquisition failure for a chunk, the wrapper reports failure instead of installing an incomplete result. [Pinned call and defaults](https://github.com/sys-bio/AAAIM/blob/fdbd0ab5d23809bb59b7e0cb4b0e77323a4eec2f/core/annotation_workflow.py#L1752-L1790) · [Pinned return](https://github.com/sys-bio/AAAIM/blob/fdbd0ab5d23809bb59b7e0cb4b0e77323a4eec2f/core/annotation_workflow.py#L2545-L2575)

Set `AAAIM_CHECKOUT` to an independently managed local checkout at `sys-bio/AAAIM@fdbd0ab5d23809bb59b7e0cb4b0e77323a4eec2f`. The bridge checks the Git revision and tracked `core` and `utils` sources. Its Python 3.12 interpreter must have the pinned checkout's dependencies and the direct reference data must already be available to that checkout. The installation and data stay outside the companion repository.

The toolbar supports OpenAI model names beginning with `gpt-` and the pinned OpenRouter prefixes `openrouter/` and `meta-llama/`. The bridge reads `OPENAI_API_KEY` or `OPENROUTER_API_KEY` from its launch environment. The browser receives only credential availability. The provider starts unselected, and the user confirms model-derived data transfer and potential charges before each run. [Pinned provider routing](https://github.com/sys-bio/AAAIM/blob/fdbd0ab5d23809bb59b7e0cb4b0e77323a4eec2f/core/llm_interface.py#L348-L349) · [Credential setup](https://github.com/sys-bio/AAAIM/blob/fdbd0ab5d23809bb59b7e0cb4b0e77323a4eec2f/README.md#installation)

## Worker, session and result lifecycle

The bridge starts one separate Python worker with a private temporary copy of the imported SBML, the nonsecret configuration, and the selected provider credential. Worker standard output and error are discarded. Only fixed stage events and sanitized terminal reasons reach the Session Log. The bridge associates runs with a unique ID, the model session and its source fingerprint. Polling returns a full snapshot on change. The existing monotonic snapshot guard ignores stale responses, and the frontend logs each accepted run event once.

The GUI shows Not run, Running, Cancelling, Completed, Failed or Cancelled, elapsed time, and indeterminate progress during an active job. Import and overlapping runs are blocked while a worker is active. Cancelling terminates and reaps the worker, escalating to a kill if necessary. A cancelled result cannot replace an active result set. Cancellation cannot undo provider requests or charges already incurred. A failed or cancelled attempt leaves previous results and review decisions available for retry. A successful rerun replaces previous results only after confirmation when reviews exist.

The existing adapter translates species rows into contract 1.2. The bridge overlays only result and classification fields on the imported species. Original bytes, stable identifiers, model annotations and reaction elements stay as imported. Recommendations and alternatives retain the adapter's identity and component groups. Reaction elements remain unevaluated. The existing five-candidate preview does not truncate underlying results. Review records are separate from predictions and do not change the SBML.

## Original automated verification

Verification used a synthetic AAAIM module behind the real subprocess entry point. It exercises configuration, responsive polling and navigation, cancellation, retry, sanitized failure and preservation of prior results, stale-response rejection, result display and the existing model, review and Session Log regressions. No provider call, model download or real biological-model inference was performed.

- **77 tests passed**, including six browser tests. Run the suite with Python 3.12 using `python -m pytest -p no:cacheprovider tests -q`. The browser tests use Playwright Chromium. This run used headless Edge through `AAAIM_TEST_BROWSER`.
- **Offline frontend release build passed** with `trunk build --release --offline` and the cached WebAssembly tools.

Those tests did not import the pinned AAAIM package.

## Previous pinned AAAIM integration verification

The `c2a2ff2` checkpoint was a read-only-first check against `sys-bio/AAAIM@fdbd0ab5d23809bb59b7e0cb4b0e77323a4eec2f`. Nearby protected AAAIM trees were inspected and were not modified. No dependency was installed, no reference archive was downloaded, and no paid provider call was made.

### Local checkout, interpreter and resources at `c2a2ff2`

| Check | Result | Evidence |
| --- | --- | --- |
| Companion branch and HEAD | PASS | `phase/4b-live-species-annotation` at `ed5576383378dd143f80d8f1ed7c7749612ebd33` |
| Independently managed checkout at the pin | FAIL | `AAAIM_CHECKOUT` was unset. The pin object is absent from the local upstream and fork Git stores. No inspected worktree HEAD equalled the pin. |
| Nearby AAAIM trees accepted as the pin | FAIL | The companion rejected both nearby trees with `Use an unchanged AAAIM source checkout at fdbd0ab5d23809bb59b7e0cb4b0e77323a4eec2f.` Upstream HEAD was `27cfe4f243d658bb5fc9391a95ada90c11e42bbf`. Fork HEAD was `05118d35e4ea26eaa5acba064a3f0172a4aac617`. |
| Python 3.12 | PASS | `3.12.10` |
| Most pinned runtime packages | PASS | Isolated `py -3.12 -I` imported libsbml 5.20.5, pandas 2.2.3, numpy 2.2.2, rdflib 7.1.4, antimony 2.15.0, openai 1.78.1, chromadb 1.0.11 and transformers 5.16.1. |
| Declared pin packages `openpyxl` and `lxml` | FAIL | Both were missing from the Python 3.12 environment. [Pinned requirements](https://github.com/sys-bio/AAAIM/blob/fdbd0ab5d23809bb59b7e0cb4b0e77323a4eec2f/requirements.txt) |
| Direct species dictionaries on nearby trees | PASS as local copies only | Nearby trees contain `data/chebi/cleannames2chebi.lzma`, `data/chebi/chebi2label.lzma`, default NCBI Gene and UniProt tax 9606/10090 name files, and the default label files used by the pinned loaders. Those copies are not attached to a pin checkout. |
| Pin-tracked reference files on GitHub | PASS as published source | The pin tree publishes the ChEBI, UniProt and NCBI Gene dictionaries used by direct species search. That does not make them available to a missing local checkout. |
| Provider credentials in this environment | UNVERIFIED for live use | `OPENAI_API_KEY` and `OPENROUTER_API_KEY` were unset. Live inference was not authorized. |

The species path loads dictionaries from the checkout `data/` directory and raises `FileNotFoundError` when a required file is absent. The worker maps that exception to `resources`. [Pinned data loaders](https://github.com/sys-bio/AAAIM/blob/fdbd0ab5d23809bb59b7e0cb4b0e77323a4eec2f/core/database_search.py#L82-L140)

### Import and API compatibility at `c2a2ff2`

Pinned modules could not be imported, because no local checkout exists at the pin. Nearby unpinned trees imported `core.annotate_model` under Python 3.12 with bytecode writes disabled. That import is not evidence of pin compatibility.

Published pin sources were compared with the worker:

- `core.annotate_model(model_file, **kwargs)` remains the public entry point and forwards to `annotate_single_model`. [Pinned export](https://github.com/sys-bio/AAAIM/blob/fdbd0ab5d23809bb59b7e0cb4b0e77323a4eec2f/core/__init__.py) · [Pinned `annotate_model`](https://github.com/sys-bio/AAAIM/blob/fdbd0ab5d23809bb59b7e0cb4b0e77323a4eec2f/core/annotation_workflow.py#L2946-L2965)
- The worker keywords `annotate`, `llm_model`, `method`, `entity_type`, `database`, `save_to` and `verbose` are accepted by the pinned species signature.
- A successful species call returns `AnnotationResult` with `species_recommendations_df`. The public type hint still says `Tuple[pd.DataFrame, Dict]`. `AnnotationResult` is iterable as that pair, but it is not a tuple, so the worker's tuple check does not misclassify a successful result.
- Failure paths can still return `(empty DataFrame, {"error": ...})`. The worker treats that tuple as failure, not as a completed no-candidate table.
- Default species rows include `id`, `type`, `annotation`, `identity`, `identity_rank`, `qualifier`, `status`, `component_id`, `component_name` and `component_type`. `identity_status` and `qualifier_status` are added only when `predict_qualifiers=True`. The worker leaves that option at the pinned default `False`. The adapter already treats those columns as optional.
- For models with 50 or fewer species, the default `chunk_size`, a missing LLM body returns `{"error": "No response from LLM"}` and a provider exception returns `{"error": "LLM query failed: ..."}`. The worker maps those prefixes to `provider`. Chunked runs log `No response from LLM for chunk`, `LLM query failed for chunk` and `Failed to format prompt for chunk`; the worker watches those messages.

No concrete worker/API mismatch was demonstrated against the published pin. Runtime import of the installed pin remained **UNVERIFIED** at that checkpoint.

### Offline pinned workflow test at `c2a2ff2`

**UNVERIFIED.** The environment did not support a deterministic offline integration test of the actual pinned workflow. There was no pin checkout to place on `sys.path`, and the companion refuses the nearby trees. The existing fake AAAIM module was not used as a substitute for this check. Network access and provider calls were not attempted.

### Status translation at `c2a2ff2`

Companion-side translation was checked with the existing Phase 2 fixture and with pin-shaped rows that omit `identity_status`. This was adapter evidence, not a real AAAIM run.

| Case | Companion translation | Real pinned AAAIM output |
| --- | --- | --- |
| Legitimate no-candidate, empty `annotation` | `engine_result.status = no_candidate` | UNVERIFIED |
| Existing-only `original only` row | Existing annotation retained; GUI overview can remain Identified; `engine_result.status = unavailable` because no predicted recommendation is present | UNVERIFIED |
| Component-level recommendation with `component_id` | `scope = component`, `recommendation_available` | UNVERIFIED |
| Provider-acquisition failure | Run state `failed` with a sanitized provider reason; previous results retained. Distinct from a completed no-candidate result. | UNVERIFIED against real AAAIM |

The contract defines `unavailable` as no rows supplied, or a planned reaction dry-run. An existing-only species row is a different source shape. The overview still uses the existing whole-entity identity assertion, so the molecule is not shown as an inference error. This was already accepted adapter behaviour from Phase 2.

### Manual GUI check at `c2a2ff2`

The already-built frontend was served from `http://127.0.0.1:8765/`. `fixtures/synthetic_phase4a_model.xml` was imported. The Species annotation panel showed **Not run**. Provider confirmation was dismissed. No `/api/species` request was sent. `S_OUT`, `S_MOD` and `R_IMPORT` remained **Not run**. `S_IN` remained Identified from its existing ChEBI assertion. No worker started.

## Authorized isolated AAAIM integration environment

This checkpoint follows independent acceptance of the `c2a2ff2` documentation and Project Maintainer authorization for isolated environment setup and offline interoperability verification. No screenshot was generated, no paid API call was made, and Phase 4C was not started.

### Isolated checkout

An independent checkout of `sys-bio/AAAIM` was created at:

`C:\Users\janis\Documents\software_projects\janisshin\AAAIM-sys-bio-fdbd0ab5`

The directory is outside the companion repository and outside the protected AAAIM worktrees. It was established with a new Git repository, a depth-1 fetch of the exact pin, and a detached checkout. Nearby unpinned trees were not used as substitutes.

| Check | Result | Evidence |
| --- | --- | --- |
| Isolated checkout HEAD | PASS | `fdbd0ab5d23809bb59b7e0cb4b0e77323a4eec2f` |
| Tracked `core`, `utils` and `data` | PASS | `git status --porcelain` is empty. `git diff --quiet HEAD -- core utils data` succeeded. |
| Direct-search dictionary blobs | PASS | Working-tree hashes matched `HEAD` for `data/chebi/cleannames2chebi.lzma`, `data/chebi/chebi2label.lzma`, `data/ncbigene/names2ncbigene_bigg_organisms_protein-coding.lzma`, `data/ncbigene/ncbigene2label_bigg_organisms_protein-coding_added.lzma`, `data/uniprot/names2uniprot_human+mouse+rat.lzma` and `data/uniprot/uniprot2label_human+mouse+rat.lzma`. |
| Protected upstream HEAD | PASS | Remained `27cfe4f243d658bb5fc9391a95ada90c11e42bbf`. |
| Protected fork HEAD | PASS | Remained `05118d35e4ea26eaa5acba064a3f0172a4aac617`. Existing local fork modifications were not altered by this work. |
| Windows working-tree text hashes | Observation | `git hash-object` without Git filters differed for mixed or CRLF files including `core/__init__.py`, `core/database_search.py` and `requirements.txt`. Git still treats those files as unmodified. |

`AAAIM_CHECKOUT` for this integration environment is the isolated checkout path above. The companion `checkout_path()` check accepted that directory only at the pin.

### Isolated Python environment

A dedicated virtual environment was created at:

`C:\Users\janis\Documents\software_projects\janisshin\AAAIM-phase4b-integration-venv`

It uses Python `3.12.10`. Global Python and existing project environments were not modified. Because the environment started empty, the pin's declared `requirements.txt` packages were installed there, together with `pytest` for the interoperability tests. That declared set includes a large transitive stack, including `chromadb`, `sentence-transformers`, `transformers` and `torch`. No scientific default was changed to avoid those packages. No version conflict blocked the import.

Observed package versions in the dedicated environment:

| Package | Version |
| --- | --- |
| python-libsbml | 5.20.5 |
| pandas | 2.2.3 |
| openpyxl | 3.1.5 |
| numpy | 2.2.2 |
| rapidfuzz | 4.0.1 |
| dotenv | 0.9.9 |
| rdflib | 7.1.4 |
| lxml | 6.2.1 |
| antimony | 2.15.0 |
| openai | 1.78.1 |
| requests | 2.34.2 |
| compress-pickle | 2.1.0 |
| chromadb | 1.0.11 |
| tqdm | 4.70.2 |
| sentence-transformers | 6.3.0 |
| transformers | 5.16.1 |
| torch | 2.16.0 |
| pytest | 9.2.0 |

`openpyxl` and `lxml` are present in this environment. They were among the packages missing from the earlier global Python 3.12 check.

### Reference resources

The isolated checkout already contains the tracked direct-search dictionaries used by the pinned loaders. No external reference dataset was downloaded.

| Resource | Result |
| --- | --- |
| ChEBI `cleannames2chebi.lzma` and `chebi2label.lzma` | PASS, pin-tracked and hash-matched |
| NCBI Gene default names and added label files | PASS, pin-tracked and hash-matched |
| UniProt default human+mouse+rat names and labels | PASS, pin-tracked and hash-matched |
| Offline mocked species run loaded those dictionaries | PASS, the real workflow completed without `FileNotFoundError` |

### Runtime import and entry point

**PASS.** In the dedicated environment, `from core import annotate_model` loaded `core.annotation_workflow.annotate_model` from the isolated checkout. `AnnotationResult` is available from `core.feedback`. `tests/test_pinned_species_interop.py::test_pinned_checkout_imports_public_species_entry_point` confirms the callable, the result type, and that the implementation file belongs to the configured checkout.

The worker still launches `sys.executable -I -B`. Isolated mode continues to load a `sitecustomize.py` from the interpreter site-packages. The interoperability tests use that hook only while a test is running, then restore or remove it. After the runs, `sitecustomize.py` was absent from the dedicated environment.

### Offline real-AAAIM interoperability test

**PASS** for the authorized offline path, with the findings below. The tests skip unless `AAAIM_CHECKOUT` verifies as the pin. They call the real `ReviewSession.start_species` path, which launches `companion.species_worker` against the isolated checkout. The synthetic replacement module is not used.

Provider traffic is replaced by a temporary `sitecustomize.py` mock of `openai.OpenAI`. Socket and `requests` calls raise. The mock returns a deterministic synthetic species response, or raises a mocked provider failure. Network access and external provider calls were blocked. Dummy test credentials were used only inside the test process.

The fixture is `fixtures/synthetic_phase4b_species_model.xml`. It contains slash-form and colon-form existing ChEBI annotations, an unmatched name, an existing-only lactate assertion, a synthetic complex, and one reaction.

| Path | Result | Evidence |
| --- | --- | --- |
| Worker launch and pinned import | PASS | Completed run against the pin; provenance `source_pin_aaaim` equals the pin |
| Species-only annotation | PASS | Worker still calls `annotate="species"` with the pinned defaults |
| AAAIM output generation | PASS | Real `AnnotationResult.species_recommendations_df` was written and loaded |
| Interchange translation | PASS with finding | Adapter produced contract 1.2 species results |
| Species review statuses | PASS with finding | `summary_category` matched Identified, No candidate and Suggested for the fixture cases |
| Original SBML preservation | PASS | Session source bytes remained the imported fixture bytes |
| Legitimate no-candidate | PASS | `S_UNK` translated to `no_candidate` with empty recommendations |
| Existing-only | PASS with finding | `S_LAC` retained `CHEBI:24996` and overview Identified. Engine status is `no_candidate` because AAAIM also emitted an empty unmatched row |
| Component recommendation | PASS | `S_CPLX` produced component-scoped gene and chemical recommendations; overview Suggested |
| Provider failure | PASS | Mocked provider failure produced a failed run, sanitized provider messaging, and no installed `run_id` |
| Reaction unevaluated | PASS | `R_KEEP` has no `engine_result` |
| Colon-form identifiers.org URI | Observation | The companion importer displayed `CHEBI:17234` for `S_COLON`. Pinned AAAIM collected existing ChEBI annotations only from the slash form `https://identifiers.org/chebi/CHEBI:<id>`, so `S_COLON` was `predicted only` |

The existing-only translation finding is recorded rather than silently corrected. Phase 2's saved-output fixture represents lactate as a single `original only` row, which the adapter maps to `unavailable` while the overview stays Identified. Real pinned AAAIM, when the provider returns no new lactate candidate, emits both the `original only` row and an empty unmatched row. The current adapter then maps the mixed rows to `no_candidate`. The list overview remains Identified because the existing whole-entity identity assertion is still present. Details would show the existing annotation and the engine note for No candidate. No adapter change was made in this checkpoint, because that mapping is a contract decision for independent review.

Pinned AAAIM URI collection was not changed. The companion importer continues to display both URI forms as existing annotations.

Browser rendering of a live pinned run was **UNVERIFIED**. Review statuses were checked through the same `summary_category` rule used by the GUI. The existing six browser tests, which still use the synthetic worker, passed in this environment with headless Edge.

### Current automated results

- Dedicated-environment non-browser suite, including the three pinned interoperability tests: **74 passed**. `python -m pytest -p no:cacheprovider tests -q --ignore=tests/test_review_browser.py` needs a writable pytest temporary directory. The default Windows temp location `...\Temp\pytest-of-janis` produced `PermissionError` during setup of two `tests/test_species_run.py` tests; a writable `--basetemp` under `.local` completed those tests.
- Without `AAAIM_CHECKOUT`, the three pinned interoperability tests are skipped.
- Browser regressions with the already-built frontend: **6 passed**.
- Live provider smoke test: **UNVERIFIED**. Credentials were not used for a real call.

### Remaining limits

The isolated interoperability checkpoint remains the evidence for real pinned AAAIM execution. Remaining Phase 4B work:

1. **4B.3 Annotation provenance.** Submitted separately. The existing-only mixed-row engine status remains `no_candidate`; presentation now explains that no new candidates were found and the existing model annotation was retained. [Phase 4B.3 report](phase_4b_3_report.md)
2. **4B.4 Local LLM integration.** Not started.
3. **4B.5 End-to-end local inference verification.** Not started.
4. **Gate 4B.** Maintainer approval and closure remain pending.
5. Browser rendering of results produced by the real pinned worker remains unverified.
6. The identifiers.org URI compatibility fix is separately managed in the original AAAIM repository.

Phase 4C has not begun.

## Manual review

For manual review in this workspace, use the already-built frontend. Start or restart the local bridge from the repository root with the dedicated Python 3.12 environment, with `AAAIM_CHECKOUT` pointing at the isolated pin checkout. Open `http://127.0.0.1:8765/`, import `fixtures/synthetic_phase4a_model.xml` or `fixtures/synthetic_phase4b_species_model.xml`, and open **Species annotation** in the toolbar. Verify the Not run state, model entry and credential availability. Dismiss the provider confirmation to check that the model stays unevaluated. Provider execution is subject to separate authorization for a real smoke test.

The implementation changes `companion/bridge.py`, `companion/species_run.py`, `companion/species_worker.py`, the frontend and Session Log integration, and the focused worker and browser tests. This checkpoint adds `fixtures/synthetic_phase4b_species_model.xml` and `tests/test_pinned_species_interop.py`. A forced bridge termination can leave temporary worker files outside the repository.
