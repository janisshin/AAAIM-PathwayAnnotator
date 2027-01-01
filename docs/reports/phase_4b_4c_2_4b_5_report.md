# Phase 4B.4C.2 and 4B.5 — Native local integration and end-to-end verification

**Submitted for independent review and maintainer GUI acceptance.** This companion checkpoint starts at `0d4ace99c597233ac6aa4bdedbf20854d1de40d8`. The Project Maintainer approved closure of Phase 4B.4B and Phase 4B.4C.1, a temporary pin to the verified AAAIM fork revision, reuse of the historical `aaaim` environment, and consolidation of 4B.4C.2 with 4B.5. Gate 4B remains open. Phase 4C has not begun.

Verified AAAIM revision: [`f3c98fd166759996c4831a9d5b73550f1326b512`](https://github.com/janisshin/AAAIM/commit/f3c98fd166759996c4831a9d5b73550f1326b512) on `feature/native-local-llm-provider`. [4B.4B report](https://github.com/janisshin/AAAIM/blob/f3c98fd166759996c4831a9d5b73550f1326b512/docs/phase_4b_4b_real_model_verification.md) · [4B.4C.1 report](phase_4b_4c_1_report.md) · [D016](../DECISIONS.md#d016-temporary-aaaim-fork-pin-for-native-local-inference)

## Shared Python environment

PathwayAnnotator now reuses the historical CUDA-enabled interpreter:

`C:\Users\janis\Documents\software_projects\janisshin\AAAIM\aaaim\Scripts\python.exe`

That environment already contained the verified local-inference stack: Python 3.12.10, PyTorch 2.7.1+cu128, Transformers 5.17.0, Accelerate 1.10.1 and bitsandbytes 0.48.1. It also already imported the companion runtime (`python-libsbml` 5.21.1) and AAAIM species-search packages used by the verified worktree. A dry-run install of LLGuidance 1.9.1 showed that only `llguidance-1.9.1` would be added. That package was installed. PyTorch, Transformers, Accelerate and bitsandbytes versions were unchanged. No second virtual environment was created. The archived Cook–Antotate `_local_deps` directory is not used.

Packages declared by AAAIM `requirements.txt` but unused by this species/local path, including `rdflib`, `lxml`, `openpyxl` and `compress-pickle`, were not installed. Browser tests continue to use the existing Playwright install on `py -3.12`.

## Temporary AAAIM pin and local execution

`AAAIM_CHECKOUT` must point at an unchanged checkout of `f3c98fd166759996c4831a9d5b73550f1326b512`. The existing verified feature worktree `AAAIM\_worktree_native_local_llm` was reused. Checkout verification still requires a matching Git HEAD and clean `core`/`utils` sources.

The production pin `fdbd0ab5d23809bb59b7e0cb4b0e77323a4eec2f` is replaced only for this temporary fork pin. Native local execution is enabled when the companion pin equals the verified revision. The worker still constructs `core.local_llm.LocalLLM` with:

- `device="cuda:0"`
- `quantization="nf4"`
- `max_new_tokens=1024`
- `max_total_tokens=8192`
- `prefill_chunk_size=512`

The checkpoint directory remains editable. CUDA GPU 0 and 4-bit NF4 remain fixed. Worker lifecycle, cancellation, sanitized errors, credential isolation, offline flags, review-replacement confirmation and immutable source-model bytes are unchanged. No companion-side inference implementation or local server was added.

This fork pin is temporary and must be revisited after upstream integration.

## Ranking semantics

AAAIM writes retrieval order into both `identity_rank` and `retrieval_identity_rank`. LLM ranking, when it runs, rewrites `identity_rank` and leaves `retrieval_identity_rank` unchanged. `update_annotation` remains AAAIM's source suggestion: predicted rank-1 rows are marked `add`, and later ranks `ignore`. The adapter still stores that suggestion as `source_update_annotation` and does not treat it as GUI approval.

The default species workflow used by the worker sets `top_k=3` and `n_return=3`, so AAAIM skips LLM ranking. In that case the previous companion rule treated retrieval rank 1 as a Recommended annotation and an AAAIM recommendation. That inferred LLM endorsement from retrieval rank.

Live translation now compares the two rank fields:

- If every comparable candidate has `identity_rank == retrieval_identity_rank`, the table is treated as retrieval order. Candidates stay available, ordered by `identity_rank`, under **Ranked alternatives**. Rank 1 is not placed in **Recommended annotations**.
- If any candidate's ranks differ, AAAIM changed the returned order. Rank 1 remains the post-ranking recommendation, and later ranks remain alternatives.
- Saved-output review keeps the previous rank-1 mapping, because those historical fixtures are not live runs.

Limitation: matching ranks do not prove that LLM ranking was skipped. If ranking ran and preserved retrieval order, the species table still looks like retrieval order. The companion does not invent a ranking-stage flag. The live GUI states that rank 1 is not treated as an LLM-endorsed recommendation.

## End-to-end verification

One real local run used the built frontend, loopback bridge, isolated worker, shared `aaaim` interpreter and verified AAAIM worktree. The fixture was `fixtures/synthetic_phase4b5_glucose.xml`, whose species `glucose` maps in the local ChEBI dictionary to `CHEBI:4167`, `CHEBI:42758` and `CHEBI:17234`. The checkpoint directory was the existing Qwen3-4B-Instruct-2507 snapshot `cdbee75f17c01a7cc42f958dc650907174af0554`.

| Check | Result |
| --- | --- |
| Model import and initial session | Pass. Import created an unevaluated session. |
| Local provider and checkpoint configuration | Pass. Local model was selectable, CUDA/NF4 were displayed, and the directory field accepted the snapshot path. |
| Shared-environment worker | Pass. The bridge interpreter was the `aaaim` Python. The run completed in 25.9 s. |
| Populated results | Pass. Three grounded ChEBI alternatives were installed in retrieval order. |
| Ranking representation | Pass. Details showed **Ranked alternatives** only, with no Recommended heading and no AAAIM-recommendation badge. |
| Review and Session Log | Pass. Accept recorded a current review decision. The log recorded start, completion and acceptance, and omitted the checkpoint path. |
| Original SBML bytes | Pass. Session `source_sha256` remained `4aec1a83897ac096fa6a9febb9476bfac9c6ab001835fc1fa3b4a99f5996c138`. |
| Reactions | Pass. `R_UNEVAL` remained unevaluated. |
| Hosted inference / external APIs | Pass. Run configuration was local. Browser requests stayed on `127.0.0.1:8765`. Bridge launch omitted hosted API keys. |
| GPU release | Pass. `nvidia-smi` used memory was 1,854 MiB before the run and 1,799 MiB after worker termination. |

Standalone plain-text and structured-generation smoke tests were not repeated. Cancellation, failure handling and review replacement remain covered by the existing automated tests.

## Regression verification

- Shared-interpreter non-browser suite, excluding interoperability: **93 passed**.
- Newly pinned AAAIM interoperability tests: **3 passed**.
- Browser tests: **10 passed**.
- Offline frontend release build: `trunk build --release --offline` succeeded.

## Maintainer inspection

From the PathwayAnnotator repository root, after the frontend release build already present in this workspace:

```powershell
$env:AAAIM_CHECKOUT = "C:\Users\janis\Documents\software_projects\janisshin\AAAIM\_worktree_native_local_llm"
& "C:\Users\janis\Documents\software_projects\janisshin\AAAIM\aaaim\Scripts\python.exe" -m companion.bridge
```

Open `http://127.0.0.1:8765/`, import `fixtures/synthetic_phase4b5_glucose.xml`, choose **Local model**, and enter:

`C:\Users\janis\Documents\software_projects\janisshin\AAAIM\benchmark\phase3\metabolm_grounded_comparison\_hf_cache\hub\models--Qwen--Qwen3-4B-Instruct-2507\snapshots\cdbee75f17c01a7cc42f958dc650907174af0554`

## Remaining blockers

None for this consolidated checkpoint. Gate 4B still requires independent review and maintainer GUI acceptance. The temporary fork pin must be revisited after upstream integration.
