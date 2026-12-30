# Phase 0D — AAAIM Evidence Consolidation and Comparative Compatibility Assessment

## 1. Objective

Phase 0C has passed independent review.

Phase 0D establishes the AAAIM evidence base necessary for a scientifically fair comparison against PathwayAnnotator.

AAAIM has already undergone extensive development, benchmarking, methodological investigation, manuscript preparation and reproducibility assessment.

**This phase is not a comprehensive reaudit of AAAIM.**

Its objectives are to:

1. Consolidate previously established AAAIM findings.
2. Identify appropriate candidate baseline configurations.
3. Identify existing artifacts that can eliminate unnecessary experimental reruns.
4. Assess comparison-specific compatibility with PathwayAnnotator.
5. Identify unresolved questions that materially affect subsequent phases.

Follow approved decision D012: Codex usage conservation.

Reuse existing evidence wherever possible. Do not repeat an investigation merely because it was conducted in another repository, conversation or project context.

## 2. Repository state and authorization

Companion repository:

`janisshin/AAAIM-PathwayAnnotator`

Reviewed Phase 0C branch:

`phase/0c-pathwayannotator-benchmark-audit`

Reviewed Phase 0C commit:

`4e9503a610894964959ed42f38050e9d34bd58ba`

Expected companion main:

`f8593c7483dbb64877b4c8c3985c979bbee340df`

Create:

`phase/0d-aaaim-evidence-consolidation`

Base the branch on the reviewed Phase 0C commit.

Verify the starting references before making changes.

This prompt authorizes targeted read-only inspection of existing AAAIM documentation, source references, manifests and permitted benchmark artifacts, together with scoped companion documentation changes and publication.

Do not modify either AAAIM engine repository or PathwayAnnotator.

Do not access protected held-out examples, predictions or reference labels.

Use neutral role identifiers throughout:

- Project Maintainer
- Scientific and Technical Reviewer
- Execution Agent

## 3. Execution efficiency requirements

Before inspecting implementation code, consult existing reports and manifests.

For each investigation:

1. Determine whether the question has already been answered.
2. If sufficient evidence exists, cite it and move on.
3. If evidence is incomplete, perform only the targeted inspection necessary to resolve the material gap.
4. If resolution requires substantial additional investigation, document the gap and defer it pending approval.

Do not conduct exhaustive repository searches, reconstruct completed experiments, or independently recalculate previously verified metrics.

Do not inspect individual benchmark examples unless separately authorized and scientifically necessary.

Do not create separate supporting audit documents.

The expected output is one concise evidence consolidation report, not another comprehensive description of AAAIM.

## 4. Required reading and existing evidence

Read the companion repository's:

- `docs/ROADMAP.md`
- `docs/DECISIONS.md`, particularly D012
- `docs/PROJECT_STATUS.md`
- `docs/reports/phase_0a_report.md`
- `docs/reports/phase_0c_report.md`

Prioritize the following existing AAAIM evidence sources.

### Manuscript results package

Repository: `janisshin/AAAIM`

Commit:

`ba1576697bc3ddcb349f5272b1d73352c17bc7f3`

Location:

`benchmark/results_generation/manuscript_results_v1/`

Start with `RESULTS_SUMMARY.md` and relevant manifests.

### Existing reaction benchmark documentation

Use the relevant reports and manifests identified in Phase 0A, including:

- `benchmark/data/VERSION.json`
- `benchmark/data/model_clusters.csv`
- `benchmark/data/duplicate_groups.csv`
- `benchmark/phase3/splits.csv`
- `benchmark/phase3/split_summary.json`
- `benchmark/phase3/pilot_summary.json`
- `benchmark/phase3c_validation/REPORT.md`
- `benchmark/phase3d/validation/`
- `benchmark/phase3/validation/`

Inspect aggregate or structural metadata only where held-out partitions are involved. Do not read protected test rows, reference labels or predictions.

### Existing species benchmark evidence

Consult the previously identified species benchmark reports, configurations and manifests.

Phase 0A identified:

- `benchmark/data/species_annotations.csv`
- `benchmark/data/species_evidence.csv`
- `benchmark/data/species_evidence_summary.json`
- `benchmark/manifest/model_registry.json`

Prioritize summaries and manifests. Do not inspect individual annotation records merely to reconstruct published results.

### Case studies

Reuse existing May–Sershen and Cook–Antotate reports and publication references from Phase 0A.

Do not repeat their scientific or technical investigations.

These locations are starting points, not a mandatory exhaustive reading list. Consult only the evidence necessary to answer Section 6.

If a listed path differs across branches, use the appropriate existing pinned source rather than assuming it is missing.

## 5. Record Phase 0C independent acceptance

Create:

`docs/reviews/phase_0c_review.md`

Record that the Scientific and Technical Reviewer independently:

- Verified the published Phase 0C SHA.
- Verified that Phase 0C contains six authorized Markdown changes.
- Verified the reported companion branch heads.
- Verified that main remained unchanged.
- Verified the forward-only documentation scope of the privacy commits.
- Retrieved the published audit report.
- Cross-checked principal benchmark claims against PathwayAnnotator's published aggregates, technical report and scoring implementation.
- Verified Roadmap v0.6 and decision D012.
- Accepted Phase 0C without requiring corrective work.

Resolve the prepublication report's outstanding publication and remote SHA verification item.

Record the following scientific qualifications:

- Published accuracy is conditional on pack-resolvable reference eligibility.
- Reconciled integer counts are derived from author-produced aggregates, not independent case-level rescoring.
- Development exposure is confirmed.
- Exact historical pack membership and bytes remain unverified.
- Model-family independence remains unresolved.
- EC agreement must be distinguished from chemical reaction equivalence.
- Confirmed-species evaluation supplies partial confirmation rather than a complete species oracle.
- Historical benchmark reproduction remains partially established.

Do not modify the historical Phase 0C execution report.

## 6. Essential investigations

### A. Consolidate established AAAIM benchmark evidence

Create a concise evidence table covering:

- Species annotation benchmark.
- Reaction retrieval benchmark.
- Retrieval-grounded reaction selection experiment.
- Final manuscript results.
- May–Sershen and Cook–Antotate case studies.

For each, record only:

- Scientific task.
- Dataset or partition.
- Relevant configuration.
- Established metrics.
- Pinned evidence location.
- Intended role in the comparative project.

Reuse existing published findings.

The following are previously established or identified findings to carry forward, subject to their existing provenance qualifications:

- The 969-reaction validation partition was used for configuration selection.
- The historical 163-reaction selection experiment sampled from validation and deliberately oversampled retrieval failures.
- The reconstructed reaction split contains 3,497 training, 969 validation and 1,350 test reactions.
- Cluster-aware splitting was used.
- Fine-tuned bi-encoder retrieval and reciprocal rank fusion were extensively evaluated.
- Q2 integrated representation and P1 policy were selected in the relevant Phase 3D experiments.
- May–Sershen and Cook–Antotate are integration and regression fixtures, not independent generalization benchmarks.

Do not reconstruct these findings from raw datasets.

Preserve the distinction between the historical 4,379-reaction corpus and the reconstructed 5,816-reaction dataset. Do not silently treat them as identical.

### B. Identify candidate AAAIM comparison baselines

Identify the existing scientifically justified configurations that could serve as:

1. Native AAAIM species annotation.
2. Native AAAIM reaction annotation.
3. AAAIM retrieval-only reaction annotation.
4. AAAIM retrieval-grounded reaction selection.

For each candidate, record the minimum configuration information necessary for future reproducibility:

- Source commit or release.
- Relevant checkpoint or model identifier.
- Query representation and retrieval configuration, where applicable.
- Ranking or selection policy.
- Reference database and version, where established.
- Existing evidence supporting the configuration.
- Known reproducibility limitations.

Distinguish the final manuscript configuration from experimental variants and earlier development configurations.

Where different configurations serve different purposes, preserve those distinctions.

Do not assume that the best retrieval configuration is automatically the final end-to-end annotation configuration.

Do not rerun configuration selection, compare additional models or select a winning engine.

Recommend candidate baselines for later approval.

### C. Identify reusable artifacts and avoid unnecessary reruns

Determine which existing artifacts can support subsequent phases without repeating completed AAAIM experiments.

Prioritize:

- Frozen aggregate metrics.
- Existing ranked candidate outputs.
- Published retrieval evidence.
- Configuration and dataset manifests.
- Checkpoint identifiers and recorded hashes.
- Existing end-to-end annotation results.
- Case-study regression fixtures.
- Previously established reproducibility and ranking-parity findings.

For each material artifact, classify its reuse potential:

- **Reusable as published:** Sufficient for native baseline documentation or an existing methodological conclusion.
- **Conditionally reusable:** Requires a targeted provenance or compatibility check before use.
- **New execution required:** Cannot answer the intended comparative question using existing outputs.
- **Unavailable or restricted:** Requires separate access authorization or artifact recovery.

Explain briefly why.

Do not rehash large checkpoints, rerun parity tests, regenerate predictions or duplicate archived outputs.

Preserve existing custody and publication restrictions.

In particular, distinguish reuse of frozen native results from reuse in a shared head-to-head evaluation. Existing predictions are not automatically suitable for the latter.

### D. Assess comparison-specific evaluation exposure

Do not repeat AAAIM's original dataset lineage or training leakage audit.

Instead, consolidate the existing conclusions and identify gaps introduced by the proposed PathwayAnnotator comparison.

Address:

- Whether the 969-reaction validation partition can be used for native reproduction or development comparisons.
- Whether the 1,350-reaction test partition has documented independent status.
- Whether existing records establish subsequent development exposure to that test partition.
- Whether AAAIM's species benchmark has an established independent evaluation partition.
- Whether existing model identifiers, cluster manifests and resource provenance could support a later cross-engine exposure audit.
- Whether PathwayAnnotator's BioModels-derived dictionary and development corpus may overlap with AAAIM evaluation models.
- Whether external LLM pretraining exposure remains unquantifiable.

Use existing manifests, reports and aggregate metadata.

Do not inspect protected test examples or predictions to establish their suitability.

If untouched status cannot be established through existing records, mark it unverified.

Do not perform cross-engine clustering, full membership reconstruction or new leakage experiments during this phase.

### E. Assess comparative compatibility

Using the accepted Phase 0C findings and existing AAAIM evidence, identify material differences affecting a fair comparison.

Address only the following dimensions:

**Task scope**

- Chemical species versus proteins, genes, complexes and other biological entities.
- Metabolic reactions versus other reaction classes.
- Modeling sinks, exchange reactions and other structurally excluded elements.

**Reference eligibility**

- PathwayAnnotator's pack-resolvable reference criterion.
- AAAIM's existing eligibility and reference policies.
- The need for a shared eligibility denominator independent of either engine's candidate coverage.

**Correctness criteria**

- Exact database identity.
- Verified cross-database equivalence.
- Chemical reaction equivalence.
- EC-class agreement.
- Multiple valid references.
- Erroneous or ambiguous curator annotations.

**Input information**

- Native model names and identifiers.
- Embedded database accessions.
- Species identities available during reaction annotation.
- Stoichiometry, compartments and reaction direction.
- Confirmed versus prediction-derived species anchors.

**Outputs**

- Ranked candidates.
- Selected annotations.
- Empty candidate lists and explicit abstentions.
- Unsupported or structurally excluded elements.
- Confidence and provenance information.

For each dimension, identify:

1. The established AAAIM behavior.
2. The established PathwayAnnotator behavior.
3. The implication for future shared evaluation.
4. Whether a material unresolved question remains.

Reuse the Phase 0B and Phase 0C findings rather than reinvestigating PathwayAnnotator.

Do not design or implement adapters.

Do not finalize the shared benchmark protocol; that belongs to later phases.

### F. Identify the minimum remaining work

Conclude with a prioritized list of work necessary to reach Phase 1 and Phase 2.

Separate:

- Essential prerequisites.
- Questions that can be resolved through existing evidence.
- Questions requiring new execution.
- Questions that can safely be deferred.

Explicitly identify AAAIM experiments that should not be rerun.

Recommend the smallest scientifically sufficient reproduction workload.

Where exact PathwayAnnotator historical inputs remain unavailable, carry forward the reproduction limitation rather than attempting artifact recovery during Phase 0D.

Do not initiate any proposed work.

## 7. Explicitly excluded work

Do not:

- Reaudit AAAIM's complete architecture.
- Reconstruct completed dataset lineage investigations.
- Repeat training or fine-tuning audits.
- Recalculate previously verified benchmark metrics.
- Reproduce retrieval experiments.
- Repeat ranking-parity investigations.
- Reinvestigate the case studies.
- Run either annotation engine.
- Train or fine-tune models.
- Download model weights or biological datasets.
- Install dependencies or create new environments.
- Access protected held-out examples, labels or predictions.
- Perform full model-family clustering.
- Implement adapters or integration code.
- Construct or freeze the shared benchmark.
- Select a winning engine.
- Begin Phase 0E or Phase 1.

Any proposed substantial additional investigation requires Project Maintainer approval under D012.

## 8. Evidence standards

Use existing commit-pinned reports, manifests and source links.

For each material finding, distinguish:

- Previously verified evidence.
- Newly verified evidence.
- Author-reported or historical findings.
- Inference.
- Unverified or unresolved information.

Do not promote a historical claim to independently verified status merely because it appears in an existing report.

Where a previously reviewed report already provides sufficient evidence, cite it directly. Do not trace every claim back through the original implementation.

Avoid duplicating extensive tables, benchmark outputs or manuscript text.

## 9. Required deliverables

Create or update only the following five Markdown documents.

### Main report

`docs/reports/phase_0d_report.md`

Include:

1. Executive summary.
2. Consolidated AAAIM evidence table.
3. Candidate comparison baselines.
4. Artifact reuse assessment.
5. Comparison-specific evaluation exposure.
6. Cross-engine compatibility assessment.
7. Minimum remaining work and deferred investigations.
8. Acceptance checklist.

### Independent review record

`docs/reviews/phase_0c_review.md`

Record the accepted Phase 0C findings specified in Section 5.

### Execution prompt

`docs/prompts/phase_0d.md`

Preserve this authorized prompt.

### Project status

`docs/PROJECT_STATUS.md`

Record:

- Phase 0C independently accepted.
- Phase 0D completed or partially completed, as appropriate.
- Phase 0D awaiting independent review.
- Phase 0E and Phase 1 remain unauthorized.

### Roadmap

`docs/ROADMAP.md`

Increment to v0.7.

Record Phase 0C acceptance and Phase 0D status.

Clarify the Phase 0D execution scope as evidence consolidation and comparative compatibility assessment, consistent with D012.

Preserve all established scientific objectives, product objectives, subsequent phases and decision gates.

Do not create additional audit documents or decision entries unless separately authorized.

## 10. Publication and verification

Publish the authorized documentation to:

`phase/0d-aaaim-evidence-consolidation`

Use explicitly scoped staging.

Inspect the staged diff and perform targeted publication-safety and link checks.

Verify that:

- Only the five authorized Markdown documents changed.
- No unnecessary personal identifiers were introduced.
- Protected AAAIM and PathwayAnnotator repositories were not modified.
- Companion main and previously reviewed phase branches remain unchanged.
- No protected artifacts or held-out data were accessed or published.

Use an authorized Git identity. If approval is required to reuse the previously approved no-reply identity, request it once.

Commit and push the documentation.

Independently verify that the remote branch HEAD equals the intended local commit SHA.

Do not merge, force-push, create pull requests, tag or release.

If publication or verification fails, report the blocker and stop.

## 11. Acceptance criteria

Report PASS, FAIL, UNVERIFIED or NOT APPLICABLE for:

- Phase 0C independent acceptance recorded.
- Existing AAAIM evidence reused.
- Candidate baseline configurations identified.
- Reusable artifacts classified.
- Comparison-specific exposure assessed.
- Cross-engine compatibility characterized.
- Minimum necessary reproduction work identified.
- Unnecessary reruns explicitly excluded.
- Material unresolved questions documented.
- Authorized documentation published.
- Remote SHA independently verified.
- Protected repositories and artifacts preserved.
- No unauthorized experiments or subsequent phases initiated.

Unresolved questions do not automatically require further investigation.

Phase 0D can pass with explicitly documented gaps that are appropriately deferred.

## 12. Completion handoff

Return a concise summary containing:

- Phase 0D completion status.
- Recommended candidate AAAIM baselines.
- Existing artifacts that can be reused.
- Experiments that do not need to be repeated.
- Principal comparative compatibility issues.
- Material evaluation-exposure concerns.
- Minimum remaining reproduction work.
- Deferred investigations.
- Starting and final commit SHAs.
- Verified remote SHA.
- Commit-pinned links to the five deliverables.
- Failed or unverified acceptance criteria.
- Any deviations from this prompt.

Do not paste the complete report into the conversation.

Stop after publication and verification.

Await independent review and explicit authorization before proceeding to Phase 0E.