# Phase 4A Closure and Phase 4B — Live Species Annotation

## 1. Authorization and checkpoint

The Project Maintainer has completed manual GUI inspection and approved Phase 4A. The Scientific and Technical Reviewer has independently reviewed and accepted the implementation.

The approved checkpoint is:

- Repository: `janisshin/AAAIM-PathwayAnnotator`
- Branch: `phase/4a-model-session`
- Commit: `e9acdc86dae52b41a0230224ed90bb2677b07f16`

Record Phase 4A closure in the appropriate roadmap, status and report documentation. Distinguish maintainer approval, independent source review and locally executed verification.

Commit and push the closure documentation separately.

Create `phase/4b-live-species-annotation` from the closed Phase 4A checkpoint.

Do not merge into main.

## 2. Objective and scope

Integrate live AAAIM species annotation into the existing GUI.

Use the existing AAAIM scientific implementation, not a rewritten or simplified annotation pipeline.

The authorized AAAIM source checkpoint remains:

`sys-bio/AAAIM@fdbd0ab5d23809bb59b7e0cb4b0e77323a4eec2f`

Preserve the existing dependency-pinning strategy.

Use the supported species-only execution path exposed by AAAIM's annotation workflow. Verify the exact function signatures, configuration requirements and output structures against the pinned source before implementing.

Do not independently redesign the scientific methods or project architecture.

## 3. Inference configuration

Introduce a compact annotation configuration interface accessible from the main toolbar.

Provide:

- LLM provider selection.
- Model selection or entry, according to the provider's supported configuration.
- Required credential configuration or indication that credentials are available.
- A Run species annotation control.
- Clear configuration validation and actionable error messages.

Use only providers and configuration mechanisms supported by the pinned AAAIM implementation.

Do not hardcode credentials, expose them in logs, persist them in browser storage or include them in committed files.

Before sending model-derived information to an external provider, explicitly inform the user and obtain confirmation.

Do not silently select a paid provider or initiate inference upon model import.

## 4. Execution architecture

The Python bridge remains responsible for model and session ownership.

Run AAAIM species annotation in a separate worker process so that long-running inference does not block the bridge or GUI.

The worker must operate on an isolated copy of the imported model and must not modify the original SBML bytes.

Support one active annotation run at a time.

Associate every run with:

- The active model session ID.
- A unique run ID.
- The source model fingerprint.
- Non-secret execution configuration.
- Run lifecycle state.

Use a simple polling mechanism for run status and incremental events. Do not introduce Redis, distributed queues, WebSockets or additional infrastructure unless a demonstrated blocker requires an architectural decision.

Reuse the existing session and snapshot protections. Extend them only where required to associate inference events and results with the correct model and run.

## 5. Run lifecycle and GUI

Support the following lifecycle states:

- Not run.
- Running.
- Cancelling.
- Completed.
- Failed.
- Cancelled.

Provide visible run status, elapsed time and cancellation controls.

Show quantitative progress only when AAAIM exposes reliable progress information. Otherwise, show an indeterminate progress indicator and actual execution-stage messages.

Integrate execution events into the existing collapsible Session Log.

Log meaningful lifecycle events, warnings and sanitized errors. Avoid forwarding unfiltered provider responses, credentials, prompts or model contents.

Do not reopen the Session Log automatically when new events arrive.

Disable overlapping inference runs. During an active run, prevent model replacement until the run has completed or been cancelled.

Cancellation must terminate the worker safely and prevent cancelled results from being installed as completed results. Explain that cancellation cannot necessarily reverse provider requests or costs already incurred.

Allow retry after failure or cancellation without requiring a new model import.

## 6. Result integration

Translate completed AAAIM species outputs through the existing interchange adapter and display them in the existing Molecules review interface.

Preserve:

- Stable model-element identities.
- Existing annotations.
- AAAIM recommendations and alternatives.
- Chemical, gene, protein and complex distinctions.
- Component-level evidence.
- Distinct annotation outcome statuses.
- The five-candidate display policy without truncating underlying data.

Do not manufacture confidence values, recommendations or missing evidence.

Distinguish an inference run failure from a scientifically valid no-candidate or abstention outcome.

Reaction elements remain unevaluated.

Existing review decisions must remain separate from original annotations and engine outputs.

Do not apply recommendations to the working SBML model in Phase 4B. That functionality belongs to Phase 4C.

If the user reruns species annotation after reviewing previous results, require confirmation before replacing the active result set and its associated review decisions.

Preserve interchange contract 1.2 where possible. Document and justify any necessary compatibility changes.

## 7. Verification

Use deterministic test doubles and synthetic AAAIM outputs for automated verification.

Test:

- Configuration validation.
- Successful worker execution and result translation.
- Responsive GUI during inference.
- Correct run lifecycle transitions.
- Prevention of overlapping runs.
- Cancellation and retry.
- Worker failure and sanitized error reporting.
- Rejection of stale results and events from superseded runs.
- Preservation of original model bytes and existing annotations.
- Correct species result display.
- Reaction elements remaining unevaluated.
- Existing import, navigation, review and Session Log regressions.

Keep concurrency testing focused on realistic user interactions and correctness requirements. Do not build an elaborate concurrency testing framework.

Run the existing regression suite and offline frontend release build.

Do not make paid API calls, download large models or resources, or execute a full biological-model inference run without separate authorization.

If a real inference smoke test is necessary, propose a bounded test with the exact provider, model, input size and expected cost. Stop for authorization before executing it.

## 8. Documentation and publication

Create `docs/reports/phase_4b_report.md` documenting:

- Implemented functionality and changed files.
- AAAIM entry point and dependency configuration.
- Worker lifecycle and cancellation behavior.
- Result translation.
- Verification results.
- Limitations and deviations.
- Instructions for manual GUI review.

Update the roadmap and project status.

Commit and push the implementation checkpoint even if documented blockers remain.

Verify the remote branch and return the exact commit SHA, commit URL, report link, test results and build result.

Do not generate, inspect or commit screenshots unless explicitly requested.

Do not require the Project Maintainer to repeat a successful frontend build in the same local workspace.

Do not close Phase 4B, merge into main or begin Phase 4C.

Stop at the published checkpoint for independent source review and maintainer approval.