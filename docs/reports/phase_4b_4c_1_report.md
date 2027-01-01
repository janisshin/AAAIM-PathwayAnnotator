# Phase 4B.4C.1 — Local provider configuration and offline integration

**Closed by Project Maintainer approval.** This companion checkpoint starts at `d068c507d491786fa7c8af826f72f38277a7d8d6`. Phase 4B.4A is formally closed. Phase 4B.4B later verified the native provider. Phase 4B.4C.2 continues from this offline integration. [4B.4A closure](phase_4b_4a_local_inference_investigation.md#phase-4b4a-closure) · [D015](../DECISIONS.md#d015-native-local-inference-in-aaaim) · [Published AAAIM interface](https://github.com/janisshin/AAAIM/blob/3bc213370930a79f75b237bdc9f68c3dc92fb558/docs/local_llm.md)

## Configuration and version boundary

**Local model** has one editable field for a trusted local checkpoint directory. CUDA (GPU 0) and 4-bit NF4 are informational. The local request contains `provider="local"`, `model_dir`, and an optional `replace_review` confirmation. It requires neither external-data consent nor a hosted API key. A rerun still requires confirmation if it would replace review decisions. Hosted provider configuration continues to use model identifiers, credential checks and external-data confirmation.

The bridge validates an absolute local directory with `config.json`, including Windows paths with spaces. UNC paths and client runtime overrides are rejected. AAAIM's native loader owns safetensors and runtime compatibility checks. The directory is passed privately to the worker and excluded from session metadata, result provenance and the Session Log. The local worker environment drops the hosted-provider API keys and OpenAI endpoint override, disables dotenv loading, and uses offline model settings.

The companion keeps the production pin at `fdbd0ab5d23809bb59b7e0cb4b0e77323a4eec2f` and retains existing checkout verification. That revision lacks the native provider, so the GUI shows Local model configuration with execution disabled, and the bridge rejects a valid local launch request. Only deterministic test doubles exercise the interface at `3bc213370930a79f75b237bdc9f68c3dc92fb558`. This change adds no revision override.

## Worker integration

The existing isolated species worker constructs `core.local_llm.LocalLLM` and passes the instance as `llm_model` to the unchanged species annotation call. The fixed proof-of-concept settings are `device="cuda:0"`, `quantization="nf4"`, `max_new_tokens=1024`, `max_total_tokens=8192` and `prefill_chunk_size=512`. Hosted runs still pass model strings. The companion does not load Transformers or implement model generation.

Local runs use the existing immutable source copy, progress polling, session guards, cancellation, adapter and review workflow. Worker failures report sanitized local setup or runtime reasons. Local cancellation messages omit external provider charges. Failed and cancelled attempts preserve previous results and their review decisions.

## Verification and remaining work

The focused worker and browser tests cover fixed constructor arguments, a checkpoint path with spaces, credential isolation, success, failure, cancellation, retention of review decisions, and the production revision gate. The browser tests also check conditional controls, fixed device and quantization display, and the difference between external-data consent and review-replacement confirmation.

- **100 tests passed**, including ten browser tests. The pinned external-environment interoperability tests were outside this run. They temporarily modify their test environment and do not exercise the new native interface.
- **Offline frontend release build passed** with `trunk build --release --offline`.

Generalized hardware detection, configurable device selection and configurable quantization are deferred. The proof-of-concept runtime settings, real checkpoint interoperability and production repinning remain subject to the separate Phase 4B.4B verification and authorization. No GPU model loading, inference, dependency installation, environment modification or original AAAIM changes were performed.

Implementation changes are in `companion/bridge.py`, `companion/species_run.py`, `companion/species_worker.py` and `frontend/src/species_annotation.rs`. Tests extend the existing worker doubles and browser regressions. To review locally, use the existing build, import the synthetic SBML fixture, open **Species annotation**, and choose **Local model**. The production form shows the directory field and the revision availability notice.
