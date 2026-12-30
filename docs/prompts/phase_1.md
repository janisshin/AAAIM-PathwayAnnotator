# Phase 1 — Targeted GUI Integration Design

## 1. Objective

Phase 0R has passed independent review. Roadmap v1.0 and D013 establish the active project scope.

Develop a technically grounded integration architecture for an optional AAAIM GUI extension that adapts PathwayAnnotator's graphical model presentation and human-in-the-loop annotation review functionality.

**AAAIM is the sole annotation engine. PathwayAnnotator supplies GUI and curation functionality.**

The primary engineering question is:

What is the simplest maintainable way to reuse PathwayAnnotator's GUI while removing its dependence on its native annotation algorithms and knowledge pack?

This is an architecture and implementation-planning phase, not an implementation phase.

Follow D012: Codex usage conservation.

## 2. Repository state and authorization

Companion repository:

`janisshin/AAAIM-PathwayAnnotator`

Accepted Phase 0R branch:

`phase/0r-scope-revision`

Accepted starting commit:

`ce6665aad04294adc0fcd9122fc829b68336b725`

Expected companion main:

`f8593c7483dbb64877b4c8c3985c979bbee340df`

Create:

`phase/1-gui-integration-design`

Base the new branch on the accepted Phase 0R commit.

Verify the starting references before making changes.

This prompt authorizes:

- Targeted read-only inspection of relevant AAAIM and PathwayAnnotator source files.
- Inspection of existing public interfaces, configuration files and dependency manifests.
- Architecture assessment and implementation planning.
- Scoped companion documentation changes and publication.

It does not authorize implementation, dependency installation, application builds, model inference or changes to either upstream project.

Use neutral role identifiers throughout:

- Project Maintainer
- Scientific and Technical Reviewer
- Execution Agent

## 3. Execution efficiency

Reuse existing Phase 0B and Phase 0D findings.

Do not repeat complete architecture, licensing, benchmark or scientific methodology audits.

For each investigation:

1. Consult the existing accepted evidence.
2. Identify the specific unresolved integration question.
3. Inspect only the source files necessary to resolve that question.
4. Stop once sufficient evidence exists to support an architecture recommendation.

Use GitHub source inspection where sufficient. Do not create local engine checkouts merely to read source files.

Do not generate multiple redundant audit documents.

If a material architectural uncertainty cannot be resolved through targeted static inspection, propose the smallest necessary feasibility check and request approval before executing it.

## 4. Existing evidence

Read:

- `docs/ROADMAP.md`
- `docs/DECISIONS.md`, particularly D012 and D013
- `docs/PROJECT_STATUS.md`
- `docs/reports/phase_0b_report.md`
- `docs/audits/pathwayannotator_source_map.md`
- `docs/audits/pathwayannotator_licensing_inventory.md`
- `docs/reports/phase_0d_report.md`

Use other historical documents only when necessary.

Previously reviewed PathwayAnnotator source:

Repository: `sys-bio/PathwayAnnotator`

Commit:

`f3c4448ec78f5bad22b734b076f4e37ab62bd8bd`

Previously reviewed public AAAIM source:

Repository: `sys-bio/AAAIM`

Commit:

`fdbd0ab5d23809bb59b7e0cb4b0e77323a4eec2f`

These are starting evidence pins, not automatically approved implementation pins.

Recommend implementation pins based on compatibility and stability. Do not adopt experimental AAAIM branches merely because they contain newer research configurations.

Do not investigate newer source revisions unless a concrete integration requirement warrants it.

## 5. Record Phase 0R independent acceptance

Create:

`docs/reviews/phase_0r_review.md`

Record that the Scientific and Technical Reviewer independently:

- Verified the published Phase 0R commit and remote branch SHA.
- Verified the accepted Phase 0D parent.
- Verified one forward commit containing eight authorized documentation files.
- Verified that companion main remained unchanged.
- Reviewed Roadmap v1.0, D013, README, project status, workflow and review records.
- Confirmed that AAAIM is the sole annotation engine.
- Confirmed that competitive benchmarking and hybrid development are superseded.
- Confirmed that D012 and repository protection remain intact.
- Accepted Phase 0R without corrective work.

Resolve the historical Phase 0R report's outstanding publication and remote SHA verification items.

Distinguish independently verified GitHub findings from the Execution Agent's reported local working-tree and link checks.

Do not modify the historical Phase 0R report.

## 6. Essential investigations

### A. Identify the reusable GUI components

Use the Phase 0B source map as the starting point.

Inspect the existing PathwayAnnotator GUI implementation sufficiently to identify components responsible for:

- Application layout and navigation.
- Biological model import and presentation.
- Species and reaction lists.
- Element detail views.
- Candidate annotation presentation.
- Evidence and confidence display.
- Acceptance and rejection.
- Manual annotation editing.
- Review state and progress.
- Model export.

For each material component or component group, identify:

- Source path and relevant entry point.
- Current responsibility.
- Dependencies on the native annotation engine.
- Dependencies on pack-local identifiers or knowledge-pack lookups.
- Dependencies on shared model or workspace structures.
- Recommended disposition.

Use the following dispositions:

- **Reuse directly**
- **Reuse with adaptation**
- **Replace**
- **Omit**

Identify whether the GUI can operate on externally supplied annotation candidates without executing PathwayAnnotator's native annotation engine.

If it cannot currently do so, identify the smallest architectural changes needed.

Do not enumerate every frontend component or styling file.

Focus on components that determine integration effort.

### B. Identify AAAIM's existing integration interfaces

Inspect the public AAAIM interfaces and relevant output structures.

Determine how an external application can:

- Load a biological model.
- Initiate species annotation.
- Retrieve species annotation results.
- Supply existing or corrected species annotations.
- Initiate reaction annotation.
- Retrieve reaction annotation results.
- Access candidate rankings and evidence where available.
- Distinguish selected annotations, abstentions, exclusions and failures.
- Export or apply annotations.

Identify the existing Python functions, classes, CLI interfaces or serialized outputs that can support these operations.

Determine which operations are currently exposed and which would require a companion adapter.

Pay particular attention to:

- Chemical, protein, gene and complex classifications.
- Database namespaces and accessions.
- Candidate lists versus final selections.
- Retrieval scores versus confidence.
- Stable model element identifiers.
- Annotation provenance.
- Dependencies between species and reaction annotation.

Do not modify AAAIM or implement new interfaces.

Do not execute annotation workflows.

Do not assume that internal research artifacts are stable public APIs.

### C. Determine the engine-to-GUI communication architecture

Assess a small number of plausible integration approaches.

At minimum, consider:

1. **Adapted Rust/WASM frontend with a local Python service**

   Retain useful PathwayAnnotator frontend components while communicating with AAAIM through a local service or equivalent interface.

2. **Adapted frontend with a Python process or CLI bridge**

   Use AAAIM's existing execution interfaces and serialized results through a suitable process boundary.

3. **Alternative frontend implementation using PathwayAnnotator's design and curation patterns**

   Consider this only if direct component reuse would introduce disproportionate complexity or tightly coupled dependencies.

Do not develop detailed designs for all three approaches.

Eliminate unsuitable options early using source evidence.

Assess viable approaches against:

- Amount of reusable GUI code.
- Required adaptation effort.
- Compatibility with existing AAAIM interfaces.
- Independence from PathwayAnnotator's native engine and knowledge pack.
- Support for long-running annotation jobs.
- Progress reporting and cancellation.
- Support for saved-output review.
- Local and external LLM configurations.
- Security and credential handling.
- Cross-platform feasibility.
- Installation complexity.
- Maintenance burden.
- Preservation of standalone AAAIM.

Recommend one primary architecture and explain why it is preferable.

Distinguish verified source capabilities from proposed engineering solutions.

Do not select an architecture solely because it uses familiar technologies.

### D. Establish model ownership and annotation editing boundaries

Determine how the existing PathwayAnnotator model workspace, editing and export functionality could interact with AAAIM.

Address the following questions:

- Which component owns the authoritative biological model?
- How are GUI review states associated with stable model element identifiers?
- How are existing annotations represented?
- How are proposed annotations kept separate from accepted annotations?
- How are accepted, rejected and manually corrected annotations recorded?
- How can accepted species identities inform subsequent AAAIM reaction annotation?
- How should downstream reaction recommendations be handled when relevant species identities change?
- Which component applies approved annotation changes?
- Which component exports the final biological model?

Compare retaining PathwayAnnotator's existing model-editing/export layer against using AAAIM's existing model-handling functionality or a minimal companion model-editing layer.

Reuse Phase 0B's findings concerning potential SBML serialization limitations.

Recommend a model ownership and export strategy that minimizes the risk of modifying unrelated model content.

Preserve:

- Mathematical expressions.
- Species and reaction identifiers.
- Compartments.
- Stoichiometry.
- Reaction directionality.
- Existing annotations.
- Supported metadata and SBML extensions.

Do not perform round-trip experiments during this phase.

Identify the specific regression tests required later.

### E. Assess dependencies, licensing and attribution

Reuse the accepted Phase 0B licensing inventory.

Inspect only the dependencies and license information relevant to the recommended GUI reuse approach.

Identify:

- Required PathwayAnnotator source components.
- Applicable code licenses.
- Required copyright and attribution notices.
- Relevant third-party frontend dependencies.
- Whether the proposed architecture can exclude native annotation-engine dependencies.
- Whether the proposed architecture can exclude knowledge-pack assets.
- Any additional runtime or build dependencies.
- Any material distribution restrictions.

Distinguish:

- Development dependencies.
- Build dependencies.
- End-user runtime dependencies.

The intended extension must not require users to download or construct PathwayAnnotator's annotation knowledge pack.

The Project Maintainer previously reported permission to adapt PathwayAnnotator. Do not infer official upstream endorsement or broader redistribution permissions.

If a material licensing uncertainty remains, document it and identify the minimum resolution needed.

Do not perform a comprehensive third-party license audit at this stage.

### F. Define the smallest useful prototype

Based on the recommended architecture, propose the minimum implementation that demonstrates successful integration.

The initial prototype should use saved AAAIM outputs or small cleared synthetic fixtures.

It should demonstrate:

1. Loading a representative biological model.
2. Displaying species and reaction elements.
3. Displaying AAAIM annotation recommendations and available alternatives.
4. Representing chemical and nonchemical entity types.
5. Accepting, rejecting and manually editing an annotation.
6. Maintaining review state independently of engine predictions.

Live AAAIM execution is not required for the initial prototype.

Identify:

- The minimum interchange fields required.
- The GUI components to reuse.
- The components requiring adaptation.
- The minimum new companion components.
- Representative existing fixtures that can be reused.
- Essential tests.
- The recommended implementation sequence across Phases 2 and 3.

Do not finalize the interchange schema. That is Phase 2.

Do not implement the prototype. That is Phase 3.

### G. Recommend repository and development organization

Reuse the approved repository isolation strategy under D006, as revised by D013.

Recommend:

- How PathwayAnnotator-derived GUI source should be incorporated into the companion repository.
- How AAAIM should be referenced as an independent dependency.
- Where frontend, adapter, fixtures and tests should reside.
- How source provenance and upstream attribution should be preserved.
- How future upstream changes could be incorporated without excessive maintenance.
- Which toolchains will eventually be required.

Consider source vendoring, a maintained derivative, or other suitable approaches only to the extent necessary to recommend a maintainable structure.

Do not create the proposed directory structure, import upstream source code or install toolchains.

## 7. Architecture requirements

The recommended architecture must satisfy the following constraints:

1. AAAIM performs all computational annotation.
2. PathwayAnnotator's native annotation algorithms are not executed.
3. PathwayAnnotator's annotation knowledge pack is not a required dependency.
4. AAAIM's scientific annotation behavior remains unchanged.
5. Standalone AAAIM remains independent of GUI dependencies.
6. Supported protein, gene and complex annotations are not artificially restricted by the original metabolic GUI representation.
7. User review decisions remain distinct from engine recommendations.
8. Missing evidence or confidence is represented honestly.
9. Only authorized annotation changes are applied to models.
10. Existing biological and mathematical model semantics are preserved.
11. External provider credentials remain outside frontend code and published artifacts.
12. The architecture supports incremental development using saved outputs before live inference.

Prefer the simplest architecture that satisfies these requirements.

## 8. Explicitly excluded work

Do not:

- Reopen competitive annotation research.
- Run AAAIM or PathwayAnnotator annotation engines.
- Reproduce benchmarks.
- Inspect protected held-out datasets.
- Download model weights or knowledge packs.
- Install dependencies.
- Compile Rust or WASM applications.
- Build or launch the frontend.
- Implement communication services.
- Implement adapters.
- Create a new GUI.
- Import or vendor upstream source code.
- Modify AAAIM or PathwayAnnotator.
- Modify historical reports or reviewed branches.
- Finalize the interchange schema.
- Finalize packaging or release mechanisms.
- Begin Phase 2 or Phase 3.

If a narrowly scoped execution check becomes necessary to resolve a material architectural question, request Project Maintainer approval before performing it.

## 9. Required deliverables

Create or update only the following five Markdown documents.

### Main architecture report

`docs/reports/phase_1_report.md`

Include:

1. Executive summary.
2. Recommended architecture and rationale.
3. GUI component reuse map.
4. AAAIM interface assessment.
5. Engine-to-GUI communication design.
6. Model ownership and annotation editing strategy.
7. Dependency, licensing and attribution assessment.
8. Proposed repository organization.
9. Minimum prototype implementation plan.
10. Material risks, unresolved questions and acceptance checklist.

Include one clear architecture diagram using Mermaid or a concise text representation.

Consolidate the component map and dependency assessment within this report rather than creating separate audit documents.

For material source claims, provide commit-pinned links and relevant source paths.

Label findings as verified, inferred, proposed or unresolved.

### Independent review record

`docs/reviews/phase_0r_review.md`

Record the accepted Phase 0R findings specified in Section 5.

### Execution prompt

`docs/prompts/phase_1.md`

Preserve this authorized prompt.

### Project status

`docs/PROJECT_STATUS.md`

Record:

- Phase 0R independently accepted.
- Phase 1 completed or partially completed.
- Phase 1 awaiting independent review and Gate 1 approval.
- Recommended architecture remains proposed.
- Phase 2 and implementation remain unauthorized.

### Roadmap

`docs/ROADMAP.md`

Increment to v1.1.

Update phase status and reference the Phase 1 architecture report.

Do not change the approved product scope or subsequent phase objectives.

Do not record the proposed architecture as an approved decision. Architecture approval occurs at Gate 1.

## 10. Publication and verification

Publish the authorized documentation to:

`phase/1-gui-integration-design`

Use explicitly scoped staging.

Perform targeted verification that:

- Only the five authorized Markdown documents changed.
- Source references are commit-pinned where appropriate.
- The recommendation satisfies D013.
- D012 remains intact.
- No unnecessary personal identifiers were introduced.
- No restricted artifacts, credentials or private data were published.
- Relevant internal documentation links remain valid.
- Companion main and prior phase branches remain unchanged.
- Protected AAAIM and PathwayAnnotator repositories remain unchanged.

Use an authorized Git identity. Request approval once if necessary.

Commit and push the documentation.

Independently verify that the remote branch HEAD matches the intended local commit SHA.

Do not merge, force-push, create pull requests, tag or release.

If publication or verification fails, report the blocker and stop.

## 11. Acceptance criteria

Report PASS, FAIL, UNVERIFIED or NOT APPLICABLE for:

- Phase 0R independent acceptance recorded.
- Existing evidence reused.
- GUI component reuse map established.
- Native engine and knowledge-pack dependencies identified.
- Relevant AAAIM interfaces characterized.
- Communication architecture recommended.
- Model ownership and editing strategy recommended.
- Broader AAAIM entity types accommodated by the proposed design.
- Dependency and licensing implications assessed.
- Minimal prototype plan established.
- Material architectural uncertainties documented.
- D012 and D013 preserved.
- Authorized documentation published.
- Remote SHA independently verified.
- Protected repositories preserved.
- No unauthorized implementation or execution performed.

Static inspection does not establish runtime compatibility.

Do not mark proposed implementation behavior as runtime-verified.

Unresolved questions may remain if they are explicitly documented and appropriately assigned to later implementation or validation phases.

## 12. Completion handoff

Return a concise summary containing:

- Phase 1 completion status.
- Recommended architecture.
- GUI components that can be reused.
- Major components requiring adaptation.
- Proposed AAAIM communication boundary.
- Model ownership and export strategy.
- Required dependencies.
- Minimum prototype scope.
- Principal technical risks.
- Decisions requiring Gate 1 approval.
- Starting and final commit SHAs.
- Independently verified remote SHA.
- Commit-pinned links to the five deliverables.
- Failed or unverified acceptance criteria.
- Any deviations from this prompt.

Do not paste the complete architecture report into the conversation.

Stop after publication and verification.

Await independent review, Gate 1 architecture approval and explicit authorization before beginning Phase 2.

---

## Additional execution constraint — Minimum sufficient architecture assessment

Codex usage conservation is a primary execution constraint.

The purpose of Phase 1 is to select a viable integration architecture, not to resolve every engineering question associated with its eventual implementation.

Prioritize:

1. GUI coupling to the native annotation engine and knowledge pack.
2. Reusable GUI components.
3. Existing AAAIM integration entry points.
4. Communication architecture.
5. Model ownership and safe annotation export.

For all other investigations, provide only the minimum information necessary to establish architectural feasibility.

Defer detailed interface specifications, dependency inventories, comprehensive licensing reviews, platform compatibility investigations and test specifications to their respective implementation phases, unless a material issue would prevent architecture approval.

Once sufficient evidence supports a maintainable architecture satisfying D013, stop investigating and prepare the authorized deliverables.

Do not pursue completeness for its own sake. Do not resolve questions prematurely when they can be answered more efficiently during implementation.
