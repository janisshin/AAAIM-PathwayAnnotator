# AAAIM--PathwayAnnotator Expansion: Master Roadmap

**Version:** 0.7 --- AAAIM evidence consolidation and comparative compatibility, 2026-12-30\
**Status:** Phase 0A accepted for documentation and workspace planning, with outstanding verification items. Phases 0A.1, 0B and 0C independently accepted. Phase 0D complete and awaiting independent review.\
**Authority:** Project Maintainer approves phase transitions and repository changes. This document provides context, not blanket execution authorization.

## 1. Purpose and scope

Develop an optional AAAIM companion extension that reuses PathwayAnnotator’s GUI and exposes scientifically justified annotation methods while preserving standalone AAAIM. This product identity is established by Project Maintainer. Strict comparative evaluation determines which engines and defaults the extension should offer, not its identity. Accept that deterministic annotation may supersede some or all existing AAAIM annotation algorithms. Do not assume LLM superiority. Hybrid development is conditional; GUI integration is the intended deliverable. Any proposal to abandon or materially change that deliverable requires a separate explicit decision by Project Maintainer.

Repositories: - https://github.com/sys-bio/AAAIM (upstream) - https://github.com/janisshin/AAAIM (development fork) - https://github.com/sys-bio/PathwayAnnotator - https://sys-bio.github.io/PathwayAnnotator/ (application)

Project Maintainer reports permission from the PathwayAnnotator owner to integrate/adapt the project. Verify license, attribution and redistribution obligations separately. Option B is approved for modularity and isolation. The existing public companion repository is janisshin/AAAIM-PathwayAnnotator. It will use independently pinned engines and isolated external working resources. Exact workspace layout, API design and packaging remain subject to approval. Upstream endorsement remains unverified.

## 2. Responsibilities and execution protocol

The Scientific and Technical Reviewer prepares phase prompts, methods and acceptance criteria, then reviews evidence and interprets results. The Execution Agent inspects local sources, manages environments, implements authorized changes, runs authorized experiments and tests, and reports the evidence. The Project Maintainer approves decisions, transfers prompts and reports, and authorizes modifications. Use these role identifiers in new project documentation, prompts, reports and reviews.

For each phase, the Scientific and Technical Reviewer designs the prompt and the Project Maintainer authorizes it. The Execution Agent performs and publishes the authorized work. The Scientific and Technical Reviewer reviews GitHub and the report, and the Project Maintainer approves progression or corrective work. Never advance automatically. Report blockers, deviations, exact commands, paths, commit SHAs, artifact hashes where applicable, and PASS/FAIL/UNVERIFIED acceptance checks. Separate verified observations from hypotheses and recommendations.

Protect existing main branches, manuscript branches, pending PRs, frozen benchmark artifacts, checkpoints, private archives and May--Sershen/Cook--Antotate case studies. No destructive Git operations, dependency changes, downloads, expensive inference, commits, pushes or upstream changes without phase-specific authorization. Do not disclose secrets or bypass permissions. Use isolated environments and pinned versions. Do not change denominators, reference labels, frozen configurations or statistical thresholds without approval.

### 2.1 Mandatory GitHub publication and independent review

The public companion repository already exists. Every authorized write-enabled phase must publish its reviewable deliverables to GitHub before requesting phase acceptance. Authorization of a write-enabled phase includes committing and pushing its approved deliverables to the approved companion repository and phase branch, unless the execution prompt explicitly restricts publication. Read-only phases, including 0A, remain exempt. Repository creation, visibility changes, upstream modifications, merges and releases require separate explicit approval.

- Use a dedicated phase or feature branch in the designated companion repository (`janisshin/AAAIM-PathwayAnnotator`). Do not push to protected AAAIM or PathwayAnnotator repositories, or directly to companion main unless specifically authorized.
- Review the diff, stage only scoped files, run required tests and create descriptive commits. Publish code, tests, configurations, documentation, manifests and permitted reproducible results. Do not publish credentials, private data, restricted artifacts, large weights or caches; provide safe manifests and hashes for excluded artifacts where appropriate.
- Push the phase branch and independently verify the remote branch HEAD equals the intended local commit SHA. Report repository URL, branch, full commit SHA, commit and comparison URLs, changed files, test results, artifact locations and any unpublished changes. Open a PR only when authorized; do not merge without approval.
- The Scientific and Technical Reviewer independently reviews the actual GitHub commit, available artifacts and execution report. The Project Maintainer approves the phase after review. If GitHub access, push, remote verification or artifact publication fails, report the blocker and stop at the review gate; do not claim publication or acceptance. If no changes were needed, report the verified existing SHA and explain why no commit was created.
- The Scientific and Technical Reviewer verified repository and commit-level access and opened the expected files. Continue to independently review the exact published commit for each authorized phase. See the [Phase 0A.1 review](reviews/phase_0a_1_review.md) and [Phase 0B review](reviews/phase_0b_review.md).

- Maintain authorized execution prompts in [docs/prompts](prompts/) and detailed execution reports in [docs/reports](reports/) as version-controlled Markdown. Update [project status](PROJECT_STATUS.md) and the [decision log](DECISIONS.md) with each authorized publication. A read-only phase may publish through a separately authorized documentation task.

### 2.2 Codex usage conservation

All subsequent phases must conserve Codex usage while preserving scientific validity, reproducibility, statistical rigor, data integrity and essential software testing. [Approved decision D012](DECISIONS.md#d012-conserve-codex-usage)

- Perform investigations only when they materially inform a scientific or engineering decision.
- Reuse verified evidence and inspect the relevant source files and functions.
- Run only the experiments needed for the current question. Begin with the smallest scientifically meaningful experiment and scale only when required.
- Prefer one substantive phase report and verify results rigorously without redundant checks.
- Defer nonessential investigations until the decision requires them. Stop investigating when sufficient evidence supports the next decision.

For any proposed substantial additional investigation, the Execution Agent must explain its expected value and obtain Project Maintainer approval before proceeding.

## 3. Consolidated roadmap

| Phase | Browser ChatGPT | In-editor agent | Required output |
| --- | --- | --- | --- |
| 0 | Audit design and review | Inventory and source audit | Verified architecture and provenance report |
| 1 | Reproduction criteria | Reproduce baselines | Reproduction report |
| 2 | Shared benchmark protocol | Construct datasets and manifests | Frozen benchmark and leakage audit |
| 3 | Experimental design | Run head-to-head experiments | Paired predictions and evidence |
| 4 | Statistical design and interpretation | Calculate metrics and resources | Comparative results and uncertainty |
| 5 | Interpret complementarity | Analyze paired errors | Decision Gate A report |
| 6 | Select justified hybrid methods | Implement approved variants | Tested hybrid prototypes |
| 7 | Independent validation design | Run locked evaluation | Decision Gate B report |
| 8 | Architecture and contracts | Verify and implement adapters | Integration design and implementation |
| 9 | User workflow design | Implement GUI | Human review interface |
| 10 | Acceptance criteria | Regression and integration tests | Scientific/software validation |
| 11 | Release review | Packaging and documentation | Decision Gate C release package |

## 4. Workstream A --- Scientific comparison

### Phase 0 --- Repository and methodology audit

-   0A (editor): read-only repository/worktree inventory, remote state, protected artifacts, computational environment, workspace options and version-pinning proposal. No cloning, fetching into existing repos, branch changes, installation or file modifications. Use the separate Phase 0A execution prompt.
-   0B (editor): audit PathwayAnnotator source for species/reaction/compartment inference, normalization, candidate generation, ranking, confidence, network propagation, stoichiometry, APIs, CLI, GUI, dependencies and licensing.
-   0C (editor): audit PathwayAnnotator benchmark, reference criteria, exclusions, knowledge-base construction, source versions, splits, potential leakage and reproducibility.
-   0D (Execution Agent): consolidate existing AAAIM evidence, identify candidate baseline configurations and reusable artifacts, assess comparison-specific exposure and compatibility, and identify the minimum remaining work. Reuse established findings under D012 and inspect new evidence only to resolve material gaps. Phase 0D does not rerun benchmarks or reaudit the full engine.
-   0E (browser): consolidate source-grounded technical and scientific assessment.
-   0F (joint): approve Phase 0 findings, workspace setup and Phase 1 protocol.

Phase 0A compared a dedicated AAAIM worktree, a separate companion repository, and an independent benchmarking workspace. Project Maintainer approved Option B, the existing companion repository outside the AAAIM checkouts, with independently pinned engines and isolated external resources. Workspace setup and source cloning require separate authorization. Gate: verified source paths, commits, methods and feasible isolation; unresolved limitations explicitly recorded.

### Phase 1 --- Reproduce existing benchmarks

Reproduce PathwayAnnotator's native benchmark and knowledge-base build at pinned versions. Reuse frozen AAAIM outputs when provenance and configurations match; rerun only where necessary and authorized. Document expected/observed results, discrepancies and environments. Verify author-reported performance rather than treating it as established comparative evidence.

Candidate AAAIM resources (inventory and provenance must be verified): species benchmark; 4,379 curated reactions across 68 models; 969-reaction validation partition; historical 163-reaction selection experiment; May--Sershen and Cook--Antotate. The 969 partition was used for configuration selection and is not an untouched test set. Case studies are regression fixtures, not independent generalization evidence. Do not assume the historical 163 set is independent.

Gate: reproducible baselines or documented and accepted deviations.

### Phase 2 --- Construct and freeze shared benchmark

Three tracks: (1) native end-to-end utility using intended resources; (2) controlled comparison with harmonized inputs, identifiers and reference criteria where feasible; (3) generalization to held-out model families. Report resource/coverage differences rather than artificially equating incompatible engines.

Cluster related models; audit duplicates and family overlap across task-specific training, knowledge-base construction, validation and test. Audit external resources for copied models and mappings. Remove target annotations and unintended reference hints from inputs. Confirm species information supplied to reaction methods is identical in controlled conditions. Document residual LLM pretraining exposure and unavailable provenance. Reserve a separate locked hybrid test partition before inspecting comparative outcomes; if unavailable, do not claim independent hybrid validation.

Freeze strict and equivalence-aware reference criteria, eligibility, denominators, dataset manifests, input transformations, primary endpoints, statistical methods and decision margins before test evaluation. Accept verified equivalent IDs and multiple valid references under the equivalence-aware protocol. Distinguish erroneous references, related but non-equivalent IDs, no database equivalent, insufficient information, and modeling sinks/bookkeeping reactions. Adjudicate disputed references independently and preferably blinded to engine identity; log changes and report sensitivity analyses.

Gate: approved frozen protocol and leakage audit. If fair isolation cannot be achieved, label affected comparisons exploratory.

### Phase 3 --- Head-to-head evaluation

Species: compare native engines on identical models; stratify small molecules, proteins, genes, complexes, generic entities, abbreviations, uninformative and misleading names. Separate common supported scope from full user-facing scope; report unsupported entities rather than silently dropping them.

Reactions: PathwayAnnotator native; PathwayAnnotator with confirmed species (if supported); AAAIM retrieval-only; AAAIM full pipeline; AAAIM with confirmed species. Use identical confirmed species inputs for controlled comparison; keep oracle-assisted results separate from native end-to-end results. Compare retrieval and final selection separately where candidate rankings exist.

Robustness suite (separate from natural benchmark): remove names/annotations, abbreviations, spelling errors, remove reaction names, reverse reaction representations, proton/water representation changes, incomplete reactions. Validate that transformations preserve intended biological meaning or explicitly label information loss.

Gate: complete paired predictions, provenance, runtime logs and documented failures for all approved conditions.

### Phase 4 --- Statistical and computational analysis

Scientific metrics: top-1 accuracy on fixed eligible denominator; Recall@3/5/10 and MRR only when meaningful rankings exist; coverage; selective accuracy; false annotation and abstention rates; appropriate exclusion; model-macro accuracy; confidence calibration and risk--coverage where supported. Report counts and denominators, unsupported cases, and both strict and equivalence-aware scores. Do not equate raw retrieval scores with calibrated confidence.

Computational metrics: cold/warm runtime, per-entity runtime, peak RAM/VRAM, API cost, storage, setup complexity, hardware and reproducibility. Separate setup/index building from inference. Repeat stochastic configurations under a predefined protocol.

Use paired effect sizes and 95% confidence intervals with model-family clustering (paired cluster bootstrap or justified alternative). Conventional McNemar only as secondary analysis with independence caveat. Prespecify primary outcomes and multiple-comparison handling. Non-inferiority margin requires scientific justification and approval before testing; two percentage points is illustrative only, not approved. Insufficient precision is inconclusive, not evidence of equivalence.

### Phase 5 --- Complementarity and decision gate A

Tabulate both correct, only PathwayAnnotator correct, only AAAIM correct, neither correct, and abstention/exclusion outcomes. Analyze disagreements with shared error taxonomy: candidate coverage, ranking, selection, naming, context, ontology granularity, reference defects and reaction representation. Report oracle union as theoretical ceiling, not attainable hybrid accuracy.

Decision Gate A (Project Maintainer + browser): - AAAIM materially better: retain primary engine where supported. - PathwayAnnotator materially better: prefer it in supported scope. - Comparable performance with lower deterministic cost: consider deterministic default. - Different strengths or complementary errors: consider targeted hybrid/routing. - Negligible incremental AAAIM value: report candidly, recommend engine changes or narrower scope, and discuss implications with Project Maintainer; do not automatically cancel the GUI extension. - Inconclusive evidence: obtain more data or qualify claims; do not force a winner.

Discuss material implications for existing manuscript claims with coauthors. Existing valid experiments are not automatically invalidated by a stronger baseline. Do not modify manuscript or frozen results without separate approval.

## 5. Workstream B --- Conditional hybrid development

### Phase 6 --- Implement only justified configurations

H1 parallel independent predictions and disagreement review; H2 deterministic-first cascade with validated fallback criteria; H3 structured and dense candidate fusion followed by grounded selection; H4 entity-specific routing; H5 iterative species/reaction contextual refinement. Select only variants supported by Phase 5 evidence. Tune routing, thresholds and fusion on development data only. Track added complexity, cost and error propagation.

### Phase 7 --- Independent hybrid validation

Evaluate selected hybrid against both standalone baselines on reserved locked data, using Phase 4 metrics. No tuning on final test outcomes. Demonstrate meaningful gains in accuracy, coverage, reliability, efficiency or measured curation burden. Decision Gate B: approve only if benefits justify complexity; otherwise retain standalone methods or stop hybrid development.

## 6. Workstream C --- Intended AAAIM GUI extension

### Phase 8 --- Integration architecture

Reuse PathwayAnnotator interface as the intended GUI foundation; report technical or licensing blockers and seek approval for any alternative. Define provider contract for native, AAAIM and validated hybrid engines as justified. Preserve entity IDs, candidates, evidence, provenance, configuration, confidence semantics, abstention/exclusion reasons and errors. Consider local Python service and existing frontend, but verify actual interfaces first. Keep standalone AAAIM behavior intact. Document local versus external API data flows and privacy implications.

### Phase 9 --- Human-in-the-loop review

Inspect evidence and alternatives; compare disagreements; accept, reject, edit, defer and selectively reannotate; preserve existing annotations unless explicitly changed; export curated SBML and audit report. Distinguish retrieval failure, ambiguity, abstention and intentional exclusion. Consider disagreement-based prioritization and measure curator burden if making usability claims.

### Phase 10 --- Integration testing

Use May--Sershen and Cook--Antotate as regression fixtures. Verify standalone/GUI prediction parity, serialization, rejected annotations not applied, preservation of existing annotations, correct sink handling, unchanged SBML mathematical semantics, provenance export/reimport, interrupted job recovery and error handling. Test supported platforms and privacy boundaries.

### Phase 11 --- Packaging and release

Prefer a separately versioned AAAIM companion repository; evaluate optional AAAIM extras, companion installation and upstream integration as distribution mechanisms. Proposed commands (not existing features): `pip install "aaaim[gui]"` and `aaaim studio`. Pin dependencies, document installation, model/data requirements, attribution, licenses, usage and limitations. Independent versioning; no release tag or publication without approval. Decision Gate C: approve only after scientific reliability, integration tests, usability and distribution requirements are met.

## 7. Current state and next action

Phase 0A was accepted for documentation and workspace planning, with outstanding verification items. Phases 0A.1, 0B and 0C were published and independently accepted. See the [Phase 0C review](reviews/phase_0c_review.md). The [Phase 0D consolidation](reports/phase_0d_report.md) awaits independent review. Phase 0E and subsequent phases, including Phase 1, require separate authorization. The separately approved execution prompt controls immediate scope. If the roadmap and prompt conflict, stop and request clarification. See [project status](PROJECT_STATUS.md), [decisions](DECISIONS.md), and the [development workflow](WORKFLOW.md).

## 8. Open decisions and limitations

This is a planning document, not a source-verified implementation specification. PathwayAnnotator's candidate ranking exposure, configurable knowledge-base exclusions, confirmed-species input support, benchmark reproducibility and licensing need verification. AAAIM baseline commit and independent test availability remain to be established. Statistical margins, sample size, exact workspace layout, GUI architecture, packaging and release timing are not approved. Update this roadmap only after reviewed decisions; maintain a dated revision history.

## 9. Revision history

- v0.1: initial comparative evaluation and integration proposal.
- v0.2: clarified that the AAAIM extension is the established product goal; comparative results determine engine selection, hybrid development and defaults. Preferred separate companion repository for isolation, not product uncertainty. No execution authorization granted.

- v0.3: added mandatory scoped commits, pushes, remote SHA verification and independent GitHub review for authorized write-enabled phases; Phase 0A remains read-only.
- v0.4: recorded the existing public companion repository, approval of Option B, repository-level browser access and the pending commit-level review, persistent phase prompts and reports, and qualified Phase 0A acceptance. Preserved the comparative methodology and phase gates.
- v0.5 (2026-12-30): recorded independent Phase 0A.1 acceptance and successful commit-level GitHub access, Phase 0B authorization and audit review status, and the continued authorization gate for subsequent phases.
- v0.6 (2026-12-30): recorded Phase 0B acceptance and Phase 0C review status, adopted neutral role identifiers, and established project-wide Codex usage conservation. The product objective, scientific methodology, phase definitions and decision gates are unchanged.
- v0.7 (2026-12-30): recorded Phase 0C acceptance and Phase 0D review status, and narrowed Phase 0D execution to evidence consolidation and comparative compatibility under D012. Product and scientific objectives, subsequent phases and decision gates are preserved.
