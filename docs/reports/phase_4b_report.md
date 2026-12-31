# Phase 4B — Live species annotation

**Submitted for independent source review and Project Maintainer approval.** This checkpoint adds explicit species annotation to the locally imported model session. [Authorization](../prompts/phase_4b.md) · [Phase 4A closure](https://github.com/janisshin/AAAIM-PathwayAnnotator/commit/d91e186019b9ff19d80ed3ec73f44bc804c1af3c)

## AAAIM entry point and configuration

The worker calls the public `core.annotate_model(model_file, **kwargs)` entry point and reads `AnnotationResult.species_recommendations_df`. The call selects `annotate="species"`, `method="direct"`, `entity_type="auto"` and the supported ChEBI, NCBI Gene and UniProt databases. Other scientific options retain the pinned workflow's defaults. The bridge does not interpret a historical empty-frame/error return as a successful no-candidate result. When the pinned workflow reports a primary acquisition failure for a chunk, the wrapper reports failure instead of installing an incomplete result. [Pinned call and defaults](https://github.com/sys-bio/AAAIM/blob/fdbd0ab5d23809bb59b7e0cb4b0e77323a4eec2f/core/annotation_workflow.py#L1752-L1790) · [Pinned return](https://github.com/sys-bio/AAAIM/blob/fdbd0ab5d23809bb59b7e0cb4b0e77323a4eec2f/core/annotation_workflow.py#L2545-L2575)

Set `AAAIM_CHECKOUT` to an independently managed local checkout at `sys-bio/AAAIM@fdbd0ab5d23809bb59b7e0cb4b0e77323a4eec2f`. The bridge checks the Git revision and tracked `core` and `utils` sources. Its Python 3.12 interpreter must have the pinned checkout's dependencies and the direct reference data must already be available to that checkout. The installation and data stay outside the companion repository.

The toolbar supports OpenAI model names beginning with `gpt-` and the pinned OpenRouter prefixes `openrouter/` and `meta-llama/`. The bridge reads `OPENAI_API_KEY` or `OPENROUTER_API_KEY` from its launch environment. The browser receives only credential availability. The provider starts unselected, and the user confirms model-derived data transfer and potential charges before each run. [Pinned provider routing](https://github.com/sys-bio/AAAIM/blob/fdbd0ab5d23809bb59b7e0cb4b0e77323a4eec2f/core/llm_interface.py#L348-L349) · [Credential setup](https://github.com/sys-bio/AAAIM/blob/fdbd0ab5d23809bb59b7e0cb4b0e77323a4eec2f/README.md#installation)

## Worker, session and result lifecycle

The bridge starts one separate Python worker with a private temporary copy of the imported SBML, the nonsecret configuration, and the selected provider credential. Worker standard output and error are discarded. Only fixed stage events and sanitized terminal reasons reach the Session Log. The bridge associates runs with a unique ID, the model session and its source fingerprint. Polling returns a full snapshot on change. The existing monotonic snapshot guard ignores stale responses, and the frontend logs each accepted run event once.

The GUI shows Not run, Running, Cancelling, Completed, Failed or Cancelled, elapsed time, and indeterminate progress during an active job. Import and overlapping runs are blocked while a worker is active. Cancelling terminates and reaps the worker, escalating to a kill if necessary. A cancelled result cannot replace an active result set. Cancellation cannot undo provider requests or charges already incurred. A failed or cancelled attempt leaves previous results and review decisions available for retry. A successful rerun replaces previous results only after confirmation when reviews exist.

The existing adapter translates species rows into contract 1.2. The bridge overlays only result and classification fields on the imported species. Original bytes, stable identifiers, model annotations and reaction elements stay as imported. Recommendations and alternatives retain the adapter's identity and component groups. Reaction elements remain unevaluated. The existing five-candidate preview does not truncate underlying results. Review records are separate from predictions and do not change the SBML.

## Verification and manual review

Verification uses a synthetic AAAIM module behind the real subprocess entry point. It exercises configuration, responsive polling and navigation, cancellation, retry, sanitized failure and preservation of prior results, stale-response rejection, result display and the existing model, review and Session Log regressions. No provider call, model download or real biological-model inference was performed.

- **77 tests passed**, including six browser tests. Run the suite with Python 3.12 using `python -m pytest -p no:cacheprovider tests -q`. The browser tests use Playwright Chromium. This run used headless Edge through `AAAIM_TEST_BROWSER`.
- **Offline frontend release build passed** with `trunk build --release --offline` and the cached WebAssembly tools.

For manual review in this workspace, use the already-built frontend. Start or restart the local bridge from the repository root with Python 3.12 using `python -m companion.bridge`. Open `http://127.0.0.1:8765/`, import `fixtures/synthetic_phase4a_model.xml`, and open **Species annotation** in the toolbar. Verify the Not run state, model entry and credential availability. Dismiss the provider confirmation to check that the model stays unevaluated. Provider execution is subject to separate authorization for a real smoke test.

The implementation changes `companion/bridge.py`, `companion/species_run.py`, `companion/species_worker.py`, the frontend and Session Log integration, and the focused worker and browser tests. The report, archived prompt, status and roadmap record the checkpoint. The local test environment did not have `AAAIM_CHECKOUT` configured, so real checkout/resource/provider interoperability is unverified. No dependency installation was performed. A forced bridge termination can leave temporary worker files outside the repository. Phase 4C has not begun.
