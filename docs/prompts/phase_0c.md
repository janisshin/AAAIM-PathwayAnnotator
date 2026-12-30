# Phase 0C — PathwayAnnotator Benchmark Methodology Audit

## 1. Objective and execution priorities

Phase 0B has passed independent review.

Phase 0C will establish whether PathwayAnnotator's published benchmark results are scientifically interpretable, reproducible and suitable for comparison against AAAIM.

**Conserving Codex usage is a primary execution constraint.**

Accordingly:

- Reuse findings already established in Phase 0A, 0A.1 and 0B.
- Do not repeat previously completed source investigations.
- Read only files relevant to the essential questions below.
- Prefer existing reports, manifests and aggregate results over reconstructing them.
- Avoid exhaustive repository searches and historical commit investigations.
- Stop investigating a question once sufficient evidence has been obtained.
- Document unresolved questions rather than pursuing diminishing returns.
- Consolidate findings into one audit report.
- Avoid unnecessary intermediate reports and verbose execution summaries.

Scientific rigor must be preserved, but exhaustive documentation is not an objective in itself.

This prompt supersedes the original Phase 0C prompt.

## 2. Repository state and authorization

Companion repository:

`janisshin/AAAIM-PathwayAnnotator`

Reviewed Phase 0B commit:

`70602f368f6189887752b498151e7db4e2024d06`

Reviewed Phase 0B branch:

`phase/0b-pathwayannotator-audit`

Expected starting main:

`f8593c7483dbb64877b4c8c3985c979bbee340df`

Primary PathwayAnnotator source:

`sys-bio/PathwayAnnotator`

Pinned source commit:

`f3c4448ec78f5bad22b734b076f4e37ab62bd8bd`

Verify the expected starting references before making changes.

This prompt authorizes:

- The documentation privacy updates specified in Section 3 across all existing companion branches, including main.
- Creation of a dedicated Phase 0C branch.
- Static source and existing-artifact inspection.
- Lightweight analysis of existing metadata and aggregate results where necessary.
- Publication of authorized documentation changes.

Do not modify either AAAIM engine repository or the upstream PathwayAnnotator repository.

## 3. Mandatory documentation privacy update

The Project Maintainer requests that their personal name no longer appear in companion repository documentation.

### 3.1 Naming convention

Replace personal references to the Project Maintainer with the neutral role identifier:

**Project Maintainer**

Use these role identifiers consistently:

- Project Maintainer
- Scientific and Technical Reviewer
- Execution Agent

Apply this convention to all future project documentation, prompts, reports and review records.

### 3.2 Branch coverage

This privacy update applies to every existing branch in the companion repository, explicitly including:

- `main`
- `phase/0a-documentation`
- `phase/0b-pathwayannotator-audit`
- Any additional existing companion branches discovered during branch inventory.

Inventory local and remote branches before editing.

Inspect tracked documentation on each branch for unnecessary personal references to the Project Maintainer.

Use targeted text searches rather than manually rereading every document.

Modify only branches containing affected documentation.

### 3.3 Preservation requirements

For historical prompts, reports, decisions and review records, changes must be limited to personal-identifier redaction.

Preserve:

- Scientific findings.
- Historical execution status.
- Original authorization boundaries.
- Source citations.
- Repository URLs.
- Commit identifiers.
- Required software authorship and licensing attribution.

Do not indiscriminately replace names belonging to other contributors.

Do not modify Git author metadata or rewrite existing Git history.

### 3.4 Publication

The Project Maintainer explicitly authorizes documentation-only privacy commits directly to existing companion branches, including main.

This is a narrow exception to the previous requirement that main remain unchanged.

Use ordinary forward commits and pushes.

Do not merge branches into one another merely to propagate privacy changes.

Do not force-push, delete branches or alter branch protection.

For branches containing no affected documentation, verify and report that no changes were necessary.

Use a descriptive commit message, such as:

`docs: replace personal references with neutral maintainer role`

Verify each affected remote branch after publication.

Report branch names, previous SHAs, resulting SHAs and whether changes were necessary.

Do not reproduce the removed personal name in the public execution report.

Existing historical commits may retain personal references. Historical removal is not authorized.

### 3.5 Phase 0C branch creation

After completing the privacy updates, create:

`phase/0c-pathwayannotator-benchmark-audit`

Base it on the privacy-updated Phase 0B branch.

Verify that the only differences between the previously reviewed Phase 0B commit and the new Phase 0C starting commit are authorized privacy edits.

Record both the original reviewed SHA and the updated starting SHA.

## 4. Required reading

Read:

- `docs/ROADMAP.md`
- `docs/PROJECT_STATUS.md`
- `docs/reports/phase_0b_report.md`

Consult other existing audit documents only when necessary to resolve a specific question.

Do not repeat the Phase 0B architecture and algorithm audit.

## 5. Record Phase 0B independent acceptance

Create:

`docs/reviews/phase_0b_review.md`

Record that the Scientific and Technical Reviewer:

- Verified the published Phase 0B commit and documentation scope.
- Retrieved the published audit documents.
- Cross-checked principal algorithmic findings against pinned PathwayAnnotator source.
- Accepted Phase 0B as a static source-code audit.
- Found no blocker requiring repetition of Phase 0B.

Resolve the three prepublication verification items concerning committed-file scope, remote publication and remote SHA verification.

Clarify that runtime behavior, benchmark accuracy, exact deployed artifact hashes, calibration, dataset exposure and redistribution clearance were not independently established.

Preserve the historical Phase 0B execution report, except for authorized personal-identifier redaction.

## 6. Essential scientific investigations

Limit Phase 0C to the following six investigations.

### A. Verify published benchmark results

Identify the principal published PathwayAnnotator benchmark and trace its reported performance.

Verify or correct the previously discussed approximate claims:

- 91% species annotation accuracy.
- 82% reaction annotation accuracy.
- 85.1% reaction accuracy under confirmed-species conditions.
- 99% correctness among High-confidence suggestions.

For each available result, identify:

- Source or report.
- Evaluation condition.
- Correct prediction count.
- Evaluation denominator.
- Relevant exclusions.
- Knowledge-pack configuration.

Distinguish author-reported results from independently verified arithmetic.

Determine whether these results originate from the same evaluation.

Do not construct an exhaustive inventory of historical experiments.

### B. Verify dataset splitting and dictionary construction

Establish:

- Which biological models were used to enrich the dictionary.
- Which models were evaluated.
- The exact every-fifth-model holdout rule, if implemented.
- Whether evaluation models were excluded before dictionary construction.
- Whether exclusion is verified through actual membership or only a declared pack-header marker.
- Whether deployment and benchmark knowledge packs differ.

Reuse Phase 0B findings about BioModels-derived dictionary enrichment.

Describe this process accurately as deterministic extraction, aggregation and filtering of existing annotation associations, not neural network training.

Recover exact dataset counts only where readily available.

Do not download bulk model collections or reconstruct the entire dictionary.

### C. Assess material leakage and development exposure

Determine whether available evidence establishes or suggests:

- Direct evaluation-model inclusion in dictionary construction.
- Related model families appearing across partitions.
- Reuse of model-specific names and identifiers.
- Repeated use of the held-out partition to develop rules, scoring weights or confidence thresholds.

Distinguish:

- Confirmed exposure.
- Potential exposure.
- Unverified exposure.
- Legitimate biological reference knowledge.

Inspect relevant split code, existing manifests, reports and directly relevant source comments.

Do not perform full-corpus clustering, exhaustive similarity analysis or comprehensive commit-history searches.

If model-family independence cannot be established efficiently, record it as unresolved and defer quantitative analysis until shared benchmark construction.

### D. Verify reference construction and scoring

Trace the native benchmark answer-key and correctness functions.

Determine:

- Which annotations qualify as references.
- Whether out-of-pack references are excluded.
- How ambiguous and multiple reference annotations are handled.
- How empty candidate lists affect accuracy.
- Whether accuracy is conditional on receiving a prediction.
- Whether unsupported entities are excluded.
- Whether reaction equivalence includes shared Rhea IDs, MetaNetX IDs, participant signatures or EC numbers.

Pay particular attention to whether EC agreement alone can cause a chemically different reaction to be graded correct.

Distinguish exact reaction identity, biochemical equivalence and enzyme-class agreement.

Explain the implications for comparison against AAAIM.

Do not modify or redesign the scoring implementation.

### E. Verify evaluation conditions

Establish what information is available to PathwayAnnotator during:

- Native end-to-end evaluation.
- Confirmed-species evaluation.
- Confirmed-reaction evaluation, if reported.

Determine:

- Whether original reference annotations are withheld from inference.
- Whether names and identifiers containing database accessions remain.
- Which species qualify for confirmation.
- Whether unconfirmed species can still become prediction-derived anchors.
- Whether reaction references remain withheld during confirmed-species evaluation.

Do not describe partial species confirmation as a complete species oracle.

Identify the minimum requirements for providing both engines with equivalent confirmed-species inputs in a future controlled comparison.

Do not implement an adapter.

### F. Establish minimum reproduction requirements

Identify the minimum requirements to reproduce the principal native benchmark during Phase 1:

- Source commit.
- Required toolchain.
- Required knowledge-pack inputs.
- Model collection and index.
- Knowledge-pack configuration.
- Build and benchmark commands.
- Expected metrics and outputs.
- Missing artifacts.
- Licensing or access blockers.

Reuse existing Phase 0B environment and dependency findings.

Classify reproduction feasibility as established, partially established or unresolved.

Do not install dependencies, build knowledge packs, compile code or execute annotation benchmarks.

## 7. Deferred investigations

Do not conduct the following during Phase 0C unless essential to resolve one of the six questions above:

- Exhaustive historical benchmark inventory.
- Full model-family clustering.
- Comprehensive dictionary-entry provenance reconstruction.
- Detailed confidence calibration analysis.
- Full novelty-stratum analysis.
- Exhaustive dependency and licensing reinvestigation.
- New statistical experiments.
- Shared benchmark construction.
- Hybrid method design.
- GUI integration planning.

Record material deferred questions briefly in the main report.

Do not create separate reports for deferred work.

## 8. Evidence and reporting requirements

For each essential finding, provide sufficient evidence to permit independent review.

Use:

- Commit-pinned source links.
- Relevant file paths and line ranges.
- Existing report or artifact links.
- Exact counts where available.

Distinguish source-verified, artifact-verified, author-reported, inferred and unverified findings.

Avoid repeating the same evidence across multiple sections.

Do not invent missing counts or claim that unresolved issues have been verified.

A concise, evidence-grounded report is preferable to a lengthy exhaustive report.

## 9. Required Phase 0C deliverables

Create or update only these five core documents, in addition to authorized privacy edits.

### Main report

`docs/reports/phase_0c_report.md`

Include:

1. Executive summary.
2. Verified benchmark results and denominators.
3. Dataset splitting and dictionary construction.
4. Material exposure and leakage findings.
5. Reference construction and scoring.
6. Evaluation conditions.
7. Minimum reproduction requirements.
8. Implications for the future AAAIM comparison.
9. Outstanding questions and deferred work.
10. Concise acceptance checklist.

### Independent review

`docs/reviews/phase_0b_review.md`

Record the Phase 0B acceptance specified above.

### Execution prompt

`docs/prompts/phase_0c.md`

Preserve this revised prompt.

### Project status

`docs/PROJECT_STATUS.md`

Record:

- Phase 0B independently accepted.
- Documentation privacy updates completed.
- Phase 0C completed or partially completed, as appropriate.
- Phase 0C awaiting independent review.
- Phase 0D remains unauthorized.

### Roadmap

`docs/ROADMAP.md`

Increment to v0.6.

Record the Phase 0B acceptance, Phase 0C status, neutral role naming convention and preference for efficient, scientifically necessary investigations.

Do not change the established product objective, scientific methodology, phase definitions or decision gates.

## 10. Execution restrictions

Do not:

- Run either annotation engine.
- Run benchmarks or inference.
- Train or fine-tune models.
- Build knowledge packs.
- Install dependencies.
- Download bulk biological datasets.
- Access protected AAAIM held-out examples or predictions.
- Modify engine repositories.
- Implement adapters or integration code.
- Select a winning engine.
- Begin Phase 0D.

If a question requires substantial additional Codex usage without materially affecting the next project decision, defer it and explain why.

## 11. Publication and verification

Use the dedicated Phase 0C branch for the scientific audit.

Use explicitly scoped staging.

Inspect the staged diff and perform targeted publication-safety and link checks.

Do not repeatedly perform identical verification operations.

Use an authorized Git identity. If approval is required to reuse the previous no-reply identity, request it once for all commits authorized by this prompt.

Commit and push the Phase 0C documentation.

Independently verify the final remote SHA against the local SHA.

Verify that:

- Existing branches received only authorized privacy changes.
- Main received no changes other than necessary privacy edits.
- The Phase 0C branch contains only authorized documentation changes.
- Protected engine repositories remain untouched.

Do not merge Phase 0C into main.

Do not create pull requests, tags or releases.

## 12. Acceptance criteria

Report PASS, FAIL or UNVERIFIED for:

- Phase 0B independent acceptance recorded.
- All existing companion branches inspected for personal references.
- Required privacy edits published and verified.
- Principal benchmark claims traced.
- Metric denominators characterized.
- Split and dictionary exclusion methodology verified.
- Material leakage risks assessed.
- Reference and reaction scoring rules verified.
- Confirmed-species evaluation characterized.
- Minimum reproduction requirements documented.
- Deferred questions explicitly identified.
- Authorized documentation published.
- Remote SHA verified.
- No unauthorized workloads or repository changes.
- Phase 0D not initiated.

An unresolved historical question does not automatically require further investigation.

## 13. Completion handoff

Return a concise summary containing:

- Phase 0C completion status.
- Verified benchmark figures and denominators.
- Principal methodological findings.
- Confirmed and potential exposure concerns.
- Reproduction blockers.
- Deferred investigations.
- Privacy update results for every existing companion branch.
- Starting and final Phase 0C SHAs.
- Verified remote SHA.
- Commit-pinned links to the five core deliverables.
- Failed or unverified acceptance criteria.
- Any deviations from this prompt.

Do not paste the complete report into the conversation.

Stop after publication and verification.

Await independent review and explicit authorization before beginning Phase 0D.