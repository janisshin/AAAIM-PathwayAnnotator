# Phase 4B — Live species annotation

**Submitted for independent source review and Project Maintainer approval. Phase 4B remains open.** This checkpoint adds explicit species annotation to the locally imported model session. Independent source review found no confirmed implementation blocker. Real pinned AAAIM interoperability is still unverified. [Authorization](../prompts/phase_4b.md) · [Phase 4A closure](https://github.com/janisshin/AAAIM-PathwayAnnotator/commit/d91e186019b9ff19d80ed3ec73f44bc804c1af3c)

The implementation remains at [`ed5576383378dd143f80d8f1ed7c7749612ebd33`](https://github.com/janisshin/AAAIM-PathwayAnnotator/commit/ed5576383378dd143f80d8f1ed7c7749612ebd33) on `phase/4b-live-species-annotation`. This verification recorded findings only. No worker, adapter or frontend code was changed.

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

## Pinned AAAIM integration verification

This was a read-only-first check against `sys-bio/AAAIM@fdbd0ab5d23809bb59b7e0cb4b0e77323a4eec2f`. Nearby protected AAAIM trees were inspected and were not modified. No dependency was installed, no reference archive was downloaded, and no paid provider call was made.

### Local checkout, interpreter and resources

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

### Import and API compatibility

Pinned modules could not be imported, because no local checkout exists at the pin. Nearby unpinned trees imported `core.annotate_model` under Python 3.12 with bytecode writes disabled. That import is not evidence of pin compatibility.

Published pin sources were compared with the worker:

- `core.annotate_model(model_file, **kwargs)` remains the public entry point and forwards to `annotate_single_model`. [Pinned export](https://github.com/sys-bio/AAAIM/blob/fdbd0ab5d23809bb59b7e0cb4b0e77323a4eec2f/core/__init__.py) · [Pinned `annotate_model`](https://github.com/sys-bio/AAAIM/blob/fdbd0ab5d23809bb59b7e0cb4b0e77323a4eec2f/core/annotation_workflow.py#L2946-L2965)
- The worker keywords `annotate`, `llm_model`, `method`, `entity_type`, `database`, `save_to` and `verbose` are accepted by the pinned species signature.
- A successful species call returns `AnnotationResult` with `species_recommendations_df`. The public type hint still says `Tuple[pd.DataFrame, Dict]`. `AnnotationResult` is iterable as that pair, but it is not a tuple, so the worker's tuple check does not misclassify a successful result.
- Failure paths can still return `(empty DataFrame, {"error": ...})`. The worker treats that tuple as failure, not as a completed no-candidate table.
- Default species rows include `id`, `type`, `annotation`, `identity`, `identity_rank`, `qualifier`, `status`, `component_id`, `component_name` and `component_type`. `identity_status` and `qualifier_status` are added only when `predict_qualifiers=True`. The worker leaves that option at the pinned default `False`. The adapter already treats those columns as optional.
- For models with 50 or fewer species, the default `chunk_size`, a missing LLM body returns `{"error": "No response from LLM"}` and a provider exception returns `{"error": "LLM query failed: ..."}`. The worker maps those prefixes to `provider`. Chunked runs log `No response from LLM for chunk`, `LLM query failed for chunk` and `Failed to format prompt for chunk`; the worker watches those messages.

No concrete worker/API mismatch was demonstrated against the published pin. Runtime import of the installed pin remains **UNVERIFIED**.

### Offline pinned workflow test

**UNVERIFIED.** The environment does not support a deterministic offline integration test of the actual pinned workflow. There is no pin checkout to place on `sys.path`, and the companion refuses the nearby trees. The existing fake AAAIM module was not used as a substitute for this check. Network access and provider calls were not attempted.

### Status translation

Companion-side translation was checked with the existing Phase 2 fixture and with pin-shaped rows that omit `identity_status`. This is adapter evidence, not a real AAAIM run.

| Case | Companion translation | Real pinned AAAIM output |
| --- | --- | --- |
| Legitimate no-candidate, empty `annotation` | `engine_result.status = no_candidate` | UNVERIFIED |
| Existing-only `original only` row | Existing annotation retained; GUI overview can remain Identified; `engine_result.status = unavailable` because no predicted recommendation is present | UNVERIFIED |
| Component-level recommendation with `component_id` | `scope = component`, `recommendation_available` | UNVERIFIED |
| Provider-acquisition failure | Run state `failed` with a sanitized provider reason; previous results retained. Distinct from a completed no-candidate result. | UNVERIFIED against real AAAIM |

The contract defines `unavailable` as no rows supplied, or a planned reaction dry-run. An existing-only species row is a different source shape. The overview still uses the existing whole-entity identity assertion, so the molecule is not shown as an inference error. This was already accepted adapter behaviour from Phase 2. It was not changed here, because the real pin output path was not executed and no Phase 4B runtime defect was demonstrated.

### Manual GUI check

The already-built frontend was served from `http://127.0.0.1:8765/`. `fixtures/synthetic_phase4a_model.xml` was imported. The Species annotation panel showed **Not run**. Provider confirmation was dismissed. No `/api/species` request was sent. `S_OUT`, `S_MOD` and `R_IMPORT` remained **Not run**. `S_IN` remained Identified from its existing ChEBI assertion. No worker started.

### Blockers and smallest remedy

Phase 4B stays open until real pin interoperability is shown. The smallest justified next step, requiring separate authorization, is:

1. Create an independently managed checkout of `sys-bio/AAAIM` at `fdbd0ab5d23809bb59b7e0cb4b0e77323a4eec2f` outside the protected AAAIM worktrees. Do not retarget those protected trees.
2. Point `AAAIM_CHECKOUT` at that checkout and confirm Git HEAD plus clean `core`/`utils`.
3. If pin import then fails, install only the missing declared packages, currently `openpyxl` and `lxml`, into the Python 3.12 environment.
4. Confirm the pin checkout contains the tracked direct-search dictionaries under `data/chebi`, `data/uniprot` and `data/ncbigene`. Nearby copies may be reused only after that checkout exists and only with authorization.
5. Rerun the offline mocked-provider integration test against that real checkout, covering worker invocation, result translation and the GUI contract, with network and provider calls blocked.

No implementation correction was made. Phase 4C has not begun.

## Manual review

For manual review in this workspace, use the already-built frontend. Start or restart the local bridge from the repository root with Python 3.12 using `python -m companion.bridge`. Open `http://127.0.0.1:8765/`, import `fixtures/synthetic_phase4a_model.xml`, and open **Species annotation** in the toolbar. Verify the Not run state, model entry and credential availability. Dismiss the provider confirmation to check that the model stays unevaluated. Provider execution is subject to separate authorization for a real smoke test.

The implementation changes `companion/bridge.py`, `companion/species_run.py`, `companion/species_worker.py`, the frontend and Session Log integration, and the focused worker and browser tests. A forced bridge termination can leave temporary worker files outside the repository.
