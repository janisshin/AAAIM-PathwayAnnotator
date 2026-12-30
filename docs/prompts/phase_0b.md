# Phase 0B — PathwayAnnotator Algorithm and Architecture Audit

## 1. Context and authorization

Read the following project documents in full before beginning:

- `docs/ROADMAP.md`
- `docs/PROJECT_STATUS.md`
- `docs/DECISIONS.md`
- `docs/WORKFLOW.md`
- `docs/reports/phase_0a_report.md`
- `docs/reports/phase_0a_1_report.md`

The designated companion repository is:

https://github.com/janisshin/AAAIM-PathwayAnnotator

Browser ChatGPT has independently reviewed and accepted Phase 0A.1.

The reviewed documentation commit is:

`a160fd52f3067bf56bca78e93d14846746e08109`

The independent review confirmed:

- The published documentation branch points to the reported commit.
- The commit is exactly one commit ahead of the original main.
- The commit contains exactly the ten authorized files.
- All expected documentation files are accessible through GitHub.
- The roadmap preserves the established product objective and comparative scientific methodology.
- Project status, decisions and workflow are consistent.
- Outstanding scientific and technical limitations remain documented.
- Phase 0B was correctly left pending authorization.
- Main remains at `f8593c7483dbb64877b4c8c3985c979bbee340df`.

The browser reviewer did not independently inspect the original local-only inputs, private report, local working tree or protected AAAIM checkouts.

Phase 0A.1 is accepted without corrective work.

Submission of this prompt by Project Maintainer authorizes Phase 0B, including the limited workspace setup and companion documentation publication described below.

## 2. Established project objective

Develop an optional AAAIM extension incorporating PathwayAnnotator's GUI.

This product identity is an approved decision, not an open research question.

The comparative scientific evaluation will determine:

- Which annotation engines should be supported.
- Which engine should be preferred by default.
- Whether AAAIM provides meaningful incremental value.
- Whether hybrid annotation is scientifically justified.
- Whether different methods should be used for different entity types or circumstances.

Do not assume that AAAIM is superior because it uses LLMs or learned retrieval.

Do not assume that PathwayAnnotator is superior because it uses structured biological knowledge.

Do not make comparative performance claims without empirical evidence.

## 3. Objectives of Phase 0B

Perform a comprehensive, source-grounded audit of PathwayAnnotator to establish:

1. Its software architecture.
2. Its complete annotation algorithms.
3. Its biological knowledge representations.
4. Its candidate generation, ranking and selection mechanisms.
5. Its confidence, ambiguity and abstention behavior.
6. Its treatment of biological context.
7. Its programmatic and graphical interfaces.
8. Its potential compatibility with AAAIM.
9. Its computational and deployment requirements.
10. Its code licensing, data licensing and attribution obligations.

The resulting report must provide sufficient technical detail to support subsequent benchmark design and integration planning.

Phase 0B is a source-code audit, not a benchmark execution or implementation phase.

## 4. Mandatory constraints

### Protected repositories

Do not modify:

- `sys-bio/AAAIM`
- `janisshin/AAAIM`
- `sys-bio/PathwayAnnotator`
- Existing AAAIM worktrees.
- Existing manuscript artifacts.
- Frozen benchmark outputs.
- Existing checkpoints and model weights.
- Private archives.

Do not change Git ownership, permissions or safe-directory settings.

Do not access held-out AAAIM test cases or restricted benchmark payloads.

### Permitted operations

This phase authorizes:

- Read-only GitHub inspection.
- Reading public PathwayAnnotator source code and documentation.
- Creating an isolated external PathwayAnnotator source checkout if necessary.
- Creating a dedicated companion documentation branch.
- Writing the authorized Phase 0B documentation.
- Committing and pushing the authorized companion documentation.
- Read-only remote SHA verification.

### Prohibited operations

Do not:

- Install Rust, Cargo, Node.js or Python dependencies.
- Create production environments.
- Compile PathwayAnnotator.
- Execute its annotation algorithms.
- Run benchmarks or inference.
- Download or rebuild biological knowledge packs.
- Download model weights or biological datasets.
- Execute repository build scripts or CI workflows.
- Modify annotation algorithms.
- Implement adapters or integration code.
- Modify the GUI.
- Create an AAAIM engine checkout.
- Change repository visibility or branch protection.
- Push changes to upstream engine repositories.
- Merge branches into companion main.
- Create pull requests, tags or releases.
- Begin Phase 0C.

If a required investigation cannot be completed through static inspection, document the limitation and propose a future verification procedure.

## 5. Task A — Establish repository state and documentation continuity

Verify:

- Companion repository root.
- Configured origin.
- Local branch and HEAD.
- Remote main HEAD.
- Remote `phase/0a-documentation` HEAD.
- Staged, unstaged and untracked files.

Expected reviewed documentation base:

`a160fd52f3067bf56bca78e93d14846746e08109`

Expected main:

`f8593c7483dbb64877b4c8c3985c979bbee340df`

If either remote reference differs unexpectedly, stop before making changes and report the discrepancy.

The two original untracked Phase 0A input documents are expected. Preserve them. Do not stage, delete or overwrite them.

Create the new branch:

`phase/0b-pathwayannotator-audit`

Base this branch on the independently reviewed Phase 0A.1 documentation commit, not the initial main commit.

This preserves cumulative documentation without requiring a premature merge.

If the branch already exists, inspect its provenance and stop if its intended use is unclear.

## 6. Task B — Record Phase 0A.1 independent acceptance

Address the two outstanding documentation housekeeping items.

### B1. Update project status

Update `docs/PROJECT_STATUS.md` to record:

- Phase 0A.1 completed, published and independently accepted.
- Reviewed commit SHA and commit-pinned GitHub link.
- Independent review date: 2026-12-30.
- Successful remote branch and commit verification.
- Phase 0B authorized through this prompt.
- Phase 0C and subsequent phases remain unauthorized.

Preserve all outstanding Phase 0A scientific and technical verification items.

At the conclusion of Phase 0B, record Phase 0B as awaiting independent review, rather than independently accepted.

### B2. Update the roadmap

Update `docs/ROADMAP.md` to reflect:

- Phase 0A.1 independent acceptance.
- Successful commit-level browser ChatGPT access.
- Phase 0B authorization and execution status.
- Continued phase-gated development.

Increment the roadmap revision to v0.5.

Add a dated revision-history entry.

Do not change the scientific methodology, phase definitions, statistical requirements, integration objective or decision gates.

### B3. Create the independent review record

Create:

`docs/reviews/phase_0a_1_review.md`

Record the browser review findings provided in Section 1 of this prompt.

Explicitly resolve the three prepublication UNVERIFIED checklist entries in the Phase 0A.1 execution report:

- Only authorized files committed: PASS.
- Remote branch successfully pushed: PASS.
- Remote commit SHA independently verified: PASS.

Also record independent confirmation that main remained unchanged.

Include commit-pinned evidence links and the comparison link against the original main.

Distinguish:

- Independent browser verification.
- In-editor agent observations.
- Items not independently verifiable through GitHub.

Do not claim that browser ChatGPT independently inspected private local files or protected worktrees.

Preserve the original Phase 0A.1 execution report as a historical record. Do not retroactively rewrite its prepublication checklist.

Link the new independent review record from project status.

### B4. Publication privacy safeguard

Because the companion repository is public, inspect the effective Git author and committer configuration before committing.

The previous published commit contains a personal email address in its Git metadata.

Do not reproduce that address in documentation or execution summaries.

If a personal email would be exposed by a new commit, report the issue and obtain Project Maintainer's approval before changing Git configuration or publishing that commit.

Do not change global Git configuration or rewrite existing commit history.

## 7. Task C — Establish the PathwayAnnotator source snapshot

Source repository:

https://github.com/sys-bio/PathwayAnnotator

Phase 0A identified the following candidate source commit:

`f3c4448ec78f5bad22b734b076f4e37ab62bd8bd`

Verify that this commit remains accessible.

Use this exact commit as the primary audit snapshot.

Do not silently substitute a newer main commit.

If current main differs, report the difference and determine whether it affects the relevance of the selected snapshot. Do not change the primary audit pin without approval.

Prefer direct GitHub source inspection where sufficient.

If a local checkout is necessary for comprehensive source inspection, create an isolated checkout outside the companion Git tree and outside both protected AAAIM repositories, consistent with the approved Option B architecture.

Proposed logical location:

`COMPANION_WORK/engines/PathwayAnnotator`

Before creating it:

- Verify the intended location is not inside a protected repository.
- Verify it does not overwrite existing files.
- Confirm that it is not an existing unrelated checkout.
- Inspect repository size and available metadata.
- Avoid unnecessary history, tags, large data files, LFS payloads and submodule downloads.
- Disable automatic LFS smudging where applicable.
- Do not initialize submodules.

Use a source-only retrieval strategy where possible.

If source retrieval would require downloading large biological resources or executing setup scripts, stop and report the issue.

Record:

- Repository URL.
- Full audited commit SHA.
- Commit date.
- Available version metadata.
- Checkout or source retrieval method.
- Relationship to current main.
- Relationship to documented application version.
- Relationship to the deployed application, if verifiable.
- Any source files unavailable for inspection.

Do not assume that the deployed web application corresponds exactly to the audited commit.

## 8. Task D — Repository architecture and execution flow

Inspect the repository tree, manifests, lockfiles, documentation, entry points and source modules.

Identify:

- Programming languages.
- Rust workspace and crate organization.
- Core annotation engine.
- Knowledge-base construction components.
- Knowledge-pack loading components.
- CLI, if present.
- WebAssembly components, if present.
- GUI and frontend components.
- Model parsing and serialization components.
- Benchmarking components.
- Test suites.
- CI and deployment configuration.
- External service dependencies.

For each component, report:

| Component | Source path | Responsibility | Inputs | Outputs | Dependencies |

Construct a source-grounded architecture diagram showing the relationship between components.

Trace the complete execution flow from:

1. User supplies a biological model.
2. Model is parsed.
3. Existing annotations and biological information are extracted.
4. Knowledge resources are loaded.
5. Species candidates are generated.
6. Species annotations are selected or refined.
7. Reaction candidates are generated.
8. Reaction annotations are selected or refined.
9. Results are presented for review.
10. Accepted annotations are exported.

Correct this sequence if the actual implementation differs.

Distinguish actual runtime behavior from proposed or documented behavior.

## 9. Task E — Species annotation algorithm

This is a primary scientific investigation.

Trace the actual species annotation call graph from public entry point to final annotation result.

### E1. Input representation

Determine which species information is consumed:

- Species identifier.
- Species name.
- Compartment.
- Existing database annotations.
- Chemical formula.
- Charge.
- SBO terms.
- Gene or protein information.
- Reaction participation.
- Other model context.

Identify mandatory and optional inputs.

Determine what happens when fields are absent, contradictory or malformed.

### E2. Normalization and identifier decoding

Inspect the actual preprocessing functions.

Determine whether the implementation performs:

- Case normalization.
- Unicode normalization.
- Greek-letter normalization.
- Punctuation handling.
- Whitespace normalization.
- Compartment suffix removal.
- BiGG identifier decoding.
- SBML identifier decoding.
- Abbreviation expansion.
- Synonym lookup.
- Formula normalization.
- Other transformations.

For each transformation, provide the exact implementation location and relevant conditions.

Identify transformations that could accidentally conflate biologically distinct entities.

### E3. Candidate generation

Identify every implemented species candidate source.

Investigate, without assuming implementation:

- Exact identifier lookup.
- Exact name matching.
- Synonym matching.
- Fuzzy matching.
- Dictionary lookup.
- Cross-database mappings.
- Formula or charge matching.
- Ontology relationships.
- Existing model annotations.
- Reaction-context evidence.
- Learned embeddings.
- External database queries.

For each implemented method, document:

- Source database or index.
- Query representation.
- Matching procedure.
- Candidate inclusion criteria.
- Candidate exclusion criteria.
- Candidate limits.
- Ordering and deduplication.
- Behavior when no candidates are found.

Clearly identify methods that are absent or unverified.

### E4. Candidate ranking and final selection

Determine:

- Whether candidates are ranked.
- How ranking scores are calculated.
- Whether evidence sources receive different weights.
- Whether matching methods have fixed precedence.
- Whether scores are additive, multiplicative or rule-based.
- Whether selection thresholds exist.
- Whether candidate margins are considered.
- How ties are resolved.
- Whether multiple annotations can be returned.
- Whether the system abstains.
- Whether the system forces a best match.
- Whether candidates can be revised later.

Provide equations or pseudocode where the implementation supports them.

Record exact numerical constants, thresholds and configuration defaults with source references.

Do not infer a mathematical scoring function from descriptive terminology alone.

### E5. Entity coverage

Determine actual support for:

- Small molecules.
- Metabolites.
- Ions.
- Proteins.
- Genes.
- Protein complexes.
- Generic biological entities.
- Modified proteins.
- Composite species.
- Pseudo-species.
- Unknown or unclassifiable entities.

Identify the supported annotation namespaces for each category.

Distinguish explicit implementation support from incidental matches and unsupported cases.

This is essential for constructing a fair common-scope benchmark against AAAIM.

## 10. Task F — Reaction annotation algorithm

Trace the complete reaction annotation call graph.

### F1. Reaction representation

Determine which inputs are used:

- Reaction identifier.
- Reaction name.
- Reactants.
- Products.
- Stoichiometric coefficients.
- Reversibility.
- Modifiers.
- Enzyme information.
- EC numbers.
- Compartment information.
- Existing reaction annotations.
- Species annotations.
- Other network context.

Identify how the internal reaction representation differs from the original SBML representation.

### F2. Candidate generation

Determine whether reaction candidates are retrieved using:

- Exact identifiers.
- Reaction names.
- Reaction signatures.
- Participant identities.
- Reactant/product sets.
- Stoichiometric fingerprints.
- Database cross-references.
- Enzyme classifications.
- Network topology.
- Other mechanisms.

Document the indexes, keys and data structures used.

Determine whether candidate generation depends on confirmed species annotations or predicted species annotations.

### F3. Reaction matching and equivalence

Inspect how the implementation handles:

- Exact participant matching.
- Partial participant matching.
- Reactant/product reversal.
- Reversible reactions.
- Stoichiometric scaling.
- Proton differences.
- Water differences.
- Charge differences.
- Compartment-specific reactions.
- Transport reactions.
- Exchange reactions.
- Sink and demand reactions.
- Lumped reactions.
- Incomplete reactions.
- Generic participants.
- Ambiguous species mappings.

For each category, report:

- Explicitly supported.
- Explicitly excluded.
- Implicitly handled.
- Unsupported.
- Unverified.

Provide source evidence for the classification.

Do not treat biological equivalence as established merely because a matching rule accepts two representations.

### F4. Ranking and selection

Determine:

- Candidate ranking method.
- Evidence combination.
- Exact and partial matching precedence.
- Score definitions.
- Confidence thresholds.
- Tie-breaking.
- Candidate limits.
- Abstention behavior.
- Multiple valid annotation support.
- Existing annotation preservation.
- Whether reaction predictions can be revised.

Identify all supported reaction output namespaces.

### F5. Confirmed-species evaluation feasibility

Determine whether PathwayAnnotator can annotate reactions using externally supplied, confirmed species annotations without replacing them.

Investigate:

- Existing API support.
- Existing CLI options.
- Internal function boundaries.
- Existing annotation preservation behavior.
- Whether a configurable annotation stage can be bypassed.
- Whether a wrapper would suffice.
- Whether a source modification would be required.

Do not implement the controlled evaluation condition.

Report its feasibility and the minimum likely future changes.

## 11. Task G — Contextual and network-based inference

Determine whether PathwayAnnotator uses relationships between species and reactions to improve annotations.

Investigate:

- Species-to-reaction information flow.
- Reaction-to-species information flow.
- Network propagation.
- Neighborhood matching.
- Candidate disambiguation using reaction context.
- Iterative refinement.
- Graph traversal.
- Global consistency checks.
- Conflict resolution.
- Existing annotations as anchors.

If iterative inference exists, document:

- Initialization.
- Update order.
- State representation.
- Candidate revision rules.
- Convergence criteria.
- Maximum iteration limits.
- Cycle handling.
- Termination conditions.
- Error propagation risks.

Distinguish:

1. One-pass use of context.
2. Repeated local refinement.
3. Global network optimization.
4. Other inference mechanisms.

Do not describe a method as graph-based optimization or iterative reasoning unless the source supports that characterization.

This investigation should establish whether PathwayAnnotator implements capabilities that could complement AAAIM's retrieval-grounded annotation approach.

## 12. Task H — Confidence, ambiguity and annotation reliability

Identify all confidence-related fields and their definitions.

Determine whether confidence represents:

- A calibrated probability.
- A heuristic score.
- An evidence category.
- A matching rule.
- A ranking margin.
- Agreement between evidence sources.
- A manually assigned label.
- Another quantity.

Trace confidence values from their creation through serialization and GUI presentation.

Investigate:

- High-confidence classifications.
- Low-confidence classifications.
- Ambiguous matches.
- Abstentions.
- No-candidate cases.
- Unsupported entities.
- Conflicting annotations.
- User-confirmed annotations.
- Provenance and evidence retention.

Determine whether confidence thresholds are configurable.

Identify whether the system distinguishes:

- No suitable candidate exists.
- No candidate was retrieved.
- Multiple candidates are plausible.
- Evidence is insufficient.
- The entity is outside supported scope.
- The entity should intentionally remain unannotated.

Do not equate heuristic confidence with empirically calibrated probability.

Calibration and benchmark verification are deferred to later phases.

## 13. Task I — Knowledge-base architecture

Identify every biological resource actually referenced by the audited implementation.

Investigate resources such as:

- BiGG.
- BRIGHT.
- ChEBI.
- BioModels.
- Other resources discovered in source.

Do not assume these resources are all used by every annotation pathway.

For each resource, document:

| Resource | Version evidence | Data representation | Annotation task | Index structure | Source location | License evidence |

Determine:

- Which resources are bundled.
- Which resources are downloaded.
- Which resources are compiled into knowledge packs.
- Which resources are loaded at runtime.
- Whether resource versions are pinned.
- Whether resource hashes are recorded.
- Whether annotations are copied from existing biological models.
- Whether reaction and species mappings share provenance.
- Whether data sources can be independently enabled or disabled.
- Whether knowledge packs can be rebuilt with excluded models.
- Whether externally supplied dictionaries or indexes are supported.

Trace the knowledge-pack construction architecture statically.

Do not download or build the knowledge pack.

Identify potential benchmark leakage mechanisms, including reuse of models or mappings from BioModels and other curated model collections.

At this stage, identify possible exposure pathways only. Detailed benchmark lineage and leakage assessment belong to Phase 0C.

## 14. Task J — Programmatic interfaces and benchmark compatibility

Determine all supported ways to invoke PathwayAnnotator without manually operating the GUI.

Investigate:

- Rust public library APIs.
- Command-line interfaces.
- WebAssembly exports.
- JavaScript bindings.
- Batch annotation entry points.
- Existing benchmark harnesses.
- Serialization formats.
- Configuration mechanisms.
- Error handling.
- Determinism and random seeds.
- Logging and evidence output.

Identify the minimum feasible programmatic interface for evaluating a collection of SBML models.

Determine whether it is possible to obtain:

- Per-species predictions.
- Per-reaction predictions.
- Ranked candidate lists.
- Raw candidate scores.
- Confidence labels.
- Evidence provenance.
- Abstention reasons.
- Unsupported entity reasons.
- Runtime information.
- Machine-readable output.

Classify each output as:

- Available through an existing public interface.
- Available internally but not exposed.
- Derivable without changing the algorithm.
- Requires implementation changes.
- Unavailable or unverified.

Propose the least invasive future benchmark adapter.

Do not implement it.

## 15. Task K — GUI architecture and AAAIM integration feasibility

The intended product remains an AAAIM extension incorporating PathwayAnnotator's GUI.

Inspect the actual frontend implementation.

Identify:

- Frontend framework and languages.
- Application entry point.
- State management.
- Model import workflow.
- Annotation invocation.
- Annotation result representation.
- Candidate presentation.
- Confidence presentation.
- User review controls.
- Accept, reject and edit behavior.
- Model visualization.
- SBML export.
- Provenance export, if present.
- Local storage or persistence.
- Background workers.
- WebAssembly boundaries.
- Network requests.
- Browser security constraints.

Determine whether the GUI is tightly coupled to the native annotation engine or whether annotation providers can be substituted.

Trace the boundary between annotation computation and result presentation.

Identify the minimum interfaces an AAAIM provider would need to satisfy.

Consider the following candidate integration architectures:

### K1. Existing frontend with a local AAAIM service

Reuse the frontend while invoking AAAIM through a local Python service.

### K2. Provider abstraction

Expose PathwayAnnotator, AAAIM and potentially a validated hybrid through a common annotation-provider contract.

### K3. File-based interchange

Allow AAAIM to generate machine-readable annotations and import them into the existing GUI.

### K4. Desktop or local application wrapper

Reuse the existing frontend with an application wrapper that manages local annotation processes.

### K5. Other source-supported architecture

Identify alternatives if the existing code suggests a simpler or more maintainable approach.

For each candidate, assess:

- Expected code changes.
- Compatibility with the existing GUI.
- Compatibility with Python-based AAAIM.
- Preservation of native PathwayAnnotator functionality.
- Deployment complexity.
- Privacy implications.
- Browser restrictions.
- Offline operation.
- Maintainability.
- Potential licensing implications.

Provide a preliminary recommendation, not an approved architectural decision.

Do not implement or select the final architecture during Phase 0B.

## 16. Task L — Model integrity and annotation semantics

Investigate how PathwayAnnotator modifies and exports biological models.

Determine:

- Whether existing annotations are preserved.
- Whether annotations are merged or replaced.
- Whether duplicate annotations are removed.
- Which biological qualifiers are used.
- Whether identifiers are normalized to identifiers.org or another representation.
- Whether model metadata is preserved.
- Whether unsupported SBML constructs are retained.
- Whether reaction stoichiometry is modified.
- Whether mathematical expressions are modified.
- Whether species, reactions or compartments are added or removed.
- Whether model export reconstructs the entire SBML document or patches the original.

Identify potential risks to model integrity.

These are source-grounded risk assessments, not proof of runtime correctness.

Actual round-trip and mathematical-semantics testing belongs to Phase 10.

## 17. Task M — Dependencies and computational requirements

Inspect manifests, lockfiles, build configurations and deployment workflows.

Identify:

- Rust edition and toolchain requirements.
- Cargo dependencies.
- Node.js or frontend build requirements.
- WebAssembly tooling.
- Python dependencies, if present.
- Native libraries.
- Operating system constraints.
- Knowledge-pack storage requirements.
- External API requirements.
- GPU requirements, if any.
- Browser requirements.

Distinguish declared requirements from measured resource usage.

Do not estimate runtime, RAM or throughput without clearly labeling the estimate and its basis.

Do not install or execute dependencies.

Recommend an isolated future environment configuration for Phase 1.

## 18. Task N — Licensing and attribution

Inspect all applicable source-code licenses, data notices, dependency manifests and resource attribution documents.

Separately investigate:

1. PathwayAnnotator source-code licensing.
2. GUI reuse and modification rights.
3. Third-party software dependency licensing.
4. Biological knowledge-base licensing.
5. Knowledge-pack redistribution rights.
6. Database-derived mapping redistribution.
7. Attribution and notice requirements.
8. Technical report and software citation requirements.
9. Potential compatibility with AAAIM's existing license.
10. Implications for the companion extension's future distribution.

Record exact source paths, license names and relevant provisions.

Project Maintainer has reported permission from the PathwayAnnotator owner to integrate or adapt the project.

Do not treat this permission as automatically resolving third-party data rights.

Do not claim official upstream endorsement.

Distinguish:

- Verified license declarations.
- Apparent obligations.
- Unresolved legal or redistribution questions.
- Matters requiring confirmation from resource owners or legal review.

Do not select or add a companion repository license during this phase.

## 19. Task O — Preliminary methodological comparison

Construct a preliminary capability comparison between PathwayAnnotator and AAAIM.

Use the approved roadmap and existing verified AAAIM documentation only.

Do not perform the full AAAIM source audit, which belongs to Phase 0D.

Compare the following dimensions:

| Dimension | PathwayAnnotator verified behavior | AAAIM documented behavior | Potential implications | Verification needed |

Include:

- Supported biological entity types.
- Knowledge-base coverage.
- Candidate generation.
- Name normalization.
- Structured matching.
- Learned retrieval.
- LLM-based selection.
- Reaction context.
- Iterative refinement.
- Candidate ranking.
- Confidence.
- Abstention.
- Provenance.
- Computational requirements.
- Programmatic interfaces.
- GUI availability.

Identify possible complementary strengths and possible redundancy.

In particular, identify mechanisms that might justify investigating:

- Deterministic-first annotation.
- AAAIM fallback.
- Entity-specific routing.
- Structured and learned candidate fusion.
- Contextual refinement.
- Disagreement-based curation.

These are hypotheses for later empirical evaluation, not approved hybrid configurations.

Do not declare a winning method.

## 20. Task P — Prepare questions for Phase 0C

Create a prioritized list of benchmark methodology questions arising from the source audit.

Include, where applicable:

- Relationship between source version and reported benchmark version.
- Knowledge-pack construction provenance.
- Model inclusion and exclusion criteria.
- Potential model-family overlap.
- Annotation reference definitions.
- Treatment of existing annotations.
- Species-confirmed reaction evaluation.
- Confidence-based selection.
- Eligibility and denominator definitions.
- Handling of ambiguous and unsupported entities.
- Reproduction feasibility.
- Missing benchmark artifacts.

Do not execute the Phase 0C investigation.

## 21. Evidence requirements

Every substantive implementation claim must be traceable to the audited source.

For each important finding, provide:

- Repository.
- Full commit SHA.
- Repository-relative source path.
- Function, type or configuration identifier.
- Relevant line range.
- Commit-pinned GitHub permalink.
- Explanation of how the evidence supports the claim.

Use the following evidence classifications:

- **SOURCE-VERIFIED:** Directly established from executable source.
- **CONFIG-VERIFIED:** Established from manifests, configuration or declared defaults.
- **TEST-DOCUMENTED:** Established as an intended behavior from test source; tests were not executed.
- **AUTHOR-REPORTED:** Described by project documentation or technical report.
- **INFERRED:** Reasonable interpretation that requires additional verification.
- **UNVERIFIED:** Insufficient evidence.

Do not conflate the existence of a function with its use in the default execution path.

Where multiple implementations exist, identify which is invoked by the relevant default entry point.

Where documentation and source disagree, record the discrepancy explicitly.

## 22. Required deliverables

Create:

`docs/prompts/phase_0b.md`

Preserve this execution prompt in publication-safe form.

Create:

`docs/reports/phase_0b_report.md`

Organize the report as follows:

A. Executive summary

B. Audited source snapshot and provenance

C. Software architecture

D. Species annotation algorithm

E. Reaction annotation algorithm

F. Contextual and network-based inference

G. Confidence and annotation reliability

H. Knowledge-base architecture

I. Programmatic interfaces and benchmark compatibility

J. GUI architecture and integration feasibility

K. Model integrity and annotation semantics

L. Dependencies and computational requirements

M. Licensing and attribution

N. Preliminary methodological comparison

O. Questions for Phase 0C

P. Limitations and unresolved issues

Q. Acceptance checklist

R. Proposed next actions

Create the following supporting documents:

- `docs/audits/pathwayannotator_source_map.md`
- `docs/audits/pathwayannotator_capability_matrix.md`
- `docs/audits/pathwayannotator_licensing_inventory.md`

The source map must provide a navigable inventory of important modules, functions, call paths and commit-pinned source links.

The capability matrix must distinguish verified, absent and unverified functionality.

The licensing inventory must distinguish code, software dependencies and biological data.

Use Mermaid diagrams or readable text diagrams where helpful.

Do not duplicate entire source files in the companion repository.

## 23. Publication safety and documentation updates

Update:

- `docs/ROADMAP.md`
- `docs/PROJECT_STATUS.md`
- `docs/DECISIONS.md`, only if recording an already approved decision.
- `README.md`, as necessary to expose new documentation.

Add links to the Phase 0A.1 independent review and Phase 0B deliverables.

Do not represent preliminary architecture recommendations or scientific hypotheses as approved decisions.

Before publication:

- Review all changed files.
- Validate internal Markdown links.
- Validate important commit-pinned source links.
- Check for personal paths, credentials and restricted information.
- Confirm that no external source checkout is staged.
- Confirm that no biological datasets, knowledge packs, weights or caches are staged.
- Confirm that no protected AAAIM artifacts are staged.
- Confirm that Phase 0C remains unauthorized.
- Confirm that the original Phase 0A.1 execution report remains unchanged.

Keep restricted evidence outside public Git.

## 24. Commit and publication protocol

Use the dedicated branch:

`phase/0b-pathwayannotator-audit`

Base it on:

`a160fd52f3067bf56bca78e93d14846746e08109`

Use explicitly scoped staging.

Do not use `git add .`.

Prefer two logical commits:

1. `docs: record independent Phase 0A.1 acceptance`
2. `docs: audit PathwayAnnotator algorithms and architecture`

A different scoped commit arrangement is acceptable if justified.

Push the authorized branch to the companion repository.

Independently verify that the remote branch SHA equals the intended final local SHA.

Recheck that main remains unchanged.

Do not merge or create a pull request.

If publication is blocked, preserve the local work and report the blocker without bypassing the relevant restriction.

## 25. Acceptance checklist

Report PASS, FAIL or UNVERIFIED with evidence for:

### Documentation continuity

- Reviewed Phase 0A.1 base verified.
- Independent Phase 0A.1 review recorded.
- Three prepublication verification items resolved.
- Original Phase 0A.1 execution report preserved.
- Project status updated.
- Roadmap v0.5 updated without scientific methodology changes.

### Source audit

- Exact PathwayAnnotator commit verified.
- Source architecture mapped.
- Default annotation execution path traced.
- Species annotation algorithm traced.
- Species candidate generation and selection characterized.
- Species entity coverage characterized.
- Reaction annotation algorithm traced.
- Reaction matching and selection characterized.
- Confirmed-species evaluation feasibility assessed.
- Contextual inference characterized.
- Confidence and abstention behavior characterized.
- Knowledge-base architecture characterized.
- Potential knowledge-base exposure pathways identified.
- Programmatic benchmark interfaces assessed.
- GUI architecture characterized.
- AAAIM integration boundaries identified.
- Model integrity risks assessed.
- Dependency requirements inventoried.
- Code and data licensing separately inventoried.
- Preliminary capability comparison completed.
- Phase 0C questions prepared.

### Scope and publication

- Protected repositories untouched.
- No held-out AAAIM cases accessed.
- No dependencies installed.
- No annotation workloads executed.
- No benchmark workloads executed.
- No integration code implemented.
- Publication-safety checks completed.
- Only authorized files committed.
- Remote branch pushed.
- Remote SHA independently verified.
- Main unchanged.
- Phase 0C not initiated.

Distinguish unavailable functionality from an incomplete investigation.

For example, a source-verified finding that an API does not expose ranked candidates can satisfy the API investigation requirement.

Do not mark a criterion PASS merely because it was mentioned in the report.

## 26. Required execution summary

Do not paste the complete audit into the agent conversation.

Return a concise summary containing:

### Execution status

- Phase: 0B.
- Status: Completed, partially completed or blocked.
- Audited PathwayAnnotator SHA.
- Companion branch.
- Starting companion SHA.
- Final local SHA.
- Verified remote SHA.
- Working tree status.
- Whether an external source checkout was created.

### Principal scientific findings

Summarize the most important findings concerning:

- Species annotation.
- Reaction annotation.
- Contextual inference.
- Confidence and abstention.
- Knowledge-base dependencies.
- Potential complementarity with AAAIM.

### Principal engineering findings

Summarize:

- GUI architecture.
- Programmatic annotation interfaces.
- Preliminary integration recommendation.
- Major integration constraints.
- Licensing or redistribution concerns.

### GitHub review links

Provide commit-pinned links to:

- Final companion commit.
- Comparison against the reviewed Phase 0A.1 base.
- Updated roadmap.
- Updated project status.
- Phase 0A.1 independent review record.
- Phase 0B report.
- Source map.
- Capability matrix.
- Licensing inventory.

### Outstanding issues

Report:

- Failed or unverified acceptance criteria.
- Deviations from this prompt.
- Publication omissions.
- Remaining blockers.
- Proposed next phase.

## 27. Stop condition

Stop after completing the source audit, publishing authorized documentation and verifying the remote commit.

Await independent browser ChatGPT review.

Do not:

- Merge into main.
- Begin Phase 0C.
- Execute benchmarks.
- Install dependencies.
- Implement integration code.
- Select a final annotation engine.
- Select a final hybrid architecture.

Phase 0B findings are evidence for subsequent decisions, not authorization to implement those decisions.