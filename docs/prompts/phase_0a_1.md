# Phase 0A.1 — Project Documentation Initialization and GitHub Publication

## 1. Authorization and context

Browser ChatGPT has reviewed the Phase 0A report.

Phase 0A is accepted for documentation and workspace planning, with explicitly documented outstanding verification items. This acceptance does not establish that every Phase 0A checklist item has passed.

The following decisions are approved:

- The project is an optional AAAIM extension incorporating PathwayAnnotator's GUI.
- Comparative evaluation will determine the supported annotation engines and their default behavior.
- Hybrid method development remains conditional on empirical evidence.
- GUI integration remains the intended product deliverable.
- Option B is approved: use the existing companion repository with independently pinned annotation engines and isolated external working resources.
- The designated repository is https://github.com/janisshin/AAAIM-PathwayAnnotator.
- The existing AAAIM repositories, manuscript artifacts, scientific results and private archives remain protected.
- Future authorized write-enabled phases must commit and push reviewable deliverables to the companion repository.
- Detailed phase reports must be maintained as version-controlled Markdown documents.
- Browser ChatGPT will independently review published deliverables before subsequent phases are authorized.

The companion repository is currently public. Do not change its visibility.

This prompt authorizes documentation initialization and publication only.

## 2. Objectives

Establish a persistent, version-controlled project documentation system that allows browser ChatGPT and future in-editor agent sessions to recover:

1. The complete master roadmap.
2. Current project progress.
3. Approved scientific and technical decisions.
4. Execution instructions for completed and future phases.
5. Detailed phase execution reports.
6. GitHub publication and independent review requirements.
7. Outstanding scientific, technical and reproducibility questions.

The documentation must accurately reflect the approved project direction without introducing new scientific conclusions.

## 3. Mandatory constraints

- Modify only the designated companion repository.
- Do not modify either existing AAAIM checkout.
- Do not modify PathwayAnnotator.
- Do not modify, restore, move or copy protected scientific artifacts.
- Do not create external engine checkouts.
- Do not install dependencies or toolchains.
- Do not execute annotation pipelines, benchmarks, model inference or scientific workloads.
- Do not change Git ownership or safe-directory settings.
- Do not modify repository visibility, access permissions or branch protection settings.
- Do not publish credentials, API keys, private datasets, unpublished restricted results or large model artifacts.
- Do not force-push.
- Do not merge into main.
- Do not create a pull request, tag or release.
- Do not proceed to Phase 0B.

Creating, committing and pushing the approved documentation branch is explicitly authorized.

## 4. Task A — Verify starting repository state

Inspect the companion repository and independently verify:

- Local repository root.
- Configured origin.
- Current branch and HEAD.
- Remote main HEAD.
- Staged, unstaged and untracked files.
- Existing documentation files.

Phase 0A reported the companion main commit as:

`f8593c7483dbb64877b4c8c3985c979bbee340df`

Verify whether this remains the current starting commit.

If main has changed unexpectedly, or unrelated working changes are present, stop and report the discrepancy before proceeding.

The previously reported untracked roadmap and Phase 0A prompt are expected inputs, not unrelated changes.

Create a dedicated documentation branch:

`phase/0a-documentation`

If that branch already exists, inspect its state and stop if its provenance or intended use is unclear.

## 5. Task B — Establish the documentation structure

Create the following structure:

```text
docs/
├── ROADMAP.md
├── PROJECT_STATUS.md
├── DECISIONS.md
├── WORKFLOW.md
├── prompts/
│   ├── phase_0a.md
│   └── phase_0a_1.md
└── reports/
    ├── phase_0a_report.md
    └── phase_0a_1_report.md
```

Use relative Markdown links between related documents.

Do not create empty placeholders for future phases.

### B1. Master roadmap

Create `docs/ROADMAP.md` from the existing approved v0.3 roadmap.

Preserve its full scientific methodology, development phases, phase gates, constraints and division of responsibilities.

Update only the following established project facts and workflow requirements:

- The companion repository already exists.
- Option B is the approved development architecture.
- The repository is currently public.
- Browser ChatGPT has verified repository-level GitHub access.
- Commit-level independent review will be verified following this publication.
- Phase reports and execution prompts must be version-controlled.
- Phase 0A has been reviewed and accepted for documentation and workspace planning, with outstanding verification items.
- GUI integration is the established intended deliverable.

Increment the roadmap revision to v0.4 and document the changes in its revision history.

Do not weaken the comparative benchmark, leakage prevention, reference adjudication, statistical analysis or scientific acceptance requirements.

Preserve the original local roadmap and prompt contents. Do not delete or overwrite the original input files without confirming that their contents have been preserved.

### B2. Project status

Create `docs/PROJECT_STATUS.md`.

Include:

- Project objective.
- Current roadmap revision.
- Designated repository.
- Current workstream and phase.
- Completed and reviewed phases.
- Pending phases.
- Current authorization.
- Outstanding blockers and verification items.
- Links to phase reports and execution prompts.
- Next proposed phase.
- Explicit statement that subsequent phases require authorization.

Record Phase 0A as:

**Accepted for documentation and workspace planning, with outstanding verification items.**

Record Phase 0A.1 as awaiting independent review after publication.

Do not mark Phase 0B as authorized.

### B3. Decision log

Create `docs/DECISIONS.md`.

Use stable decision identifiers and record:

- Decision.
- Status.
- Rationale.
- Supporting evidence.
- Implications.
- Conditions for reconsideration.

Record at minimum:

- D001: Product identity — optional AAAIM extension.
- D002: PathwayAnnotator GUI integration as the intended deliverable.
- D003: Comparative evaluation precedes annotation-engine selection.
- D004: Hybrid development is conditional on empirical results.
- D005: Existing companion repository is the designated development repository.
- D006: Option B — independently pinned engines and isolated external resources.
- D007: Existing AAAIM research artifacts remain protected.
- D008: Phase-gated development with independent browser ChatGPT review.
- D009: Mandatory GitHub publication of authorized reviewable deliverables.
- D010: Persistent version-controlled prompts and execution reports.
- D011: Publication-safe documentation for the currently public repository.

Distinguish approved decisions from proposals and unresolved questions.

Do not claim that the companion project has official upstream endorsement.

### B4. Development workflow

Create `docs/WORKFLOW.md`.

Document the following standing workflow:

1. Browser ChatGPT designs the phase and prepares the execution prompt.
2. Project Maintainer authorizes and submits the prompt.
3. The in-editor agent reads the current roadmap, project status, decision log and relevant prior reports.
4. The agent executes only the authorized scope.
5. The agent saves the detailed execution report under `docs/reports/`.
6. The agent preserves the execution prompt under `docs/prompts/` when publication is authorized.
7. The agent updates project status and records newly approved decisions.
8. The agent commits scoped, publication-safe deliverables.
9. The agent pushes the authorized branch.
10. The agent verifies the remote commit SHA independently.
11. The agent returns a concise execution summary with GitHub links.
12. Browser ChatGPT independently reviews the published work.
13. Project Maintainer and browser ChatGPT approve the phase or request corrective work.

Establish the following reporting rules:

- Every execution report must identify its phase, scope, inputs, methods, findings, evidence, limitations and acceptance checklist.
- Include exact source commit SHAs and repository-relative paths where applicable.
- Clearly distinguish verified observations, inferences and recommendations.
- Report failed tests, incomplete tasks and unexpected results.
- Never silently omit a blocker.
- Do not mark a phase as independently approved before that approval occurs.
- Read-only phases must not perform repository writes unless a separate documentation-publication task is authorized.
- Subsequent write-enabled phases should include report publication within their authorized scope.
- Large or restricted outputs must remain outside Git, with cleared manifests and hashes used where appropriate.

### B5. Execution prompts

Preserve the original Phase 0A execution prompt under:

`docs/prompts/phase_0a.md`

Include the repository-status update that was supplied after the companion repository was established.

Save this current Phase 0A.1 prompt under:

`docs/prompts/phase_0a_1.md`

Maintain the substantive instructions and distinguish any publication redactions from the original instructions.

### B6. Phase 0A report

Save the completed Phase 0A execution report under:

`docs/reports/phase_0a_report.md`

Preserve its substantive findings, evidence, tables, limitations and acceptance checklist.

Do not replace it with only an executive summary.

Because the repository is public, create a publication-safe version:

- Replace personal absolute filesystem paths with logical aliases or repository-relative paths.
- Remove unnecessary personal environment identifiers.
- Exclude sensitive private archive locations and restricted research details.
- Preserve public GitHub URLs and verified public commit SHAs.
- Preserve scientific findings that are cleared for publication.
- Preserve the distinction between verified and unverified observations.
- Record any redactions without revealing the redacted information.
- Keep the full original report locally outside the published Git tree.

If publication clearance for any unpublished scientific information is uncertain, omit that information from the public version, identify the omission generically and retain the original locally.

Add a clearly labeled browser review section recording the Phase 0A acceptance decision and outstanding verification items. Do not present this section as part of the original agent observations.

## 6. Task C — Carry forward scientific and technical issues

Ensure that the project status and relevant reports explicitly preserve the following unresolved issues from Phase 0A.

### Scientific provenance

- The relationship between the historical 4,379-reaction, 68-model corpus and the reconstructed 5,816-reaction, 74-model corpus requires investigation.
- The 969-reaction validation partition was used for development and configuration selection.
- The historical 163-reaction selection pilot was sampled from validation and oversampled failure strata.
- Neither dataset should be represented as an untouched independent test set.
- The existing 1,350-reaction test partition is a potential evaluation resource, subject to lineage, independence and leakage verification.
- AAAIM baseline selection remains unresolved.
- PathwayAnnotator knowledge-base exposure must be audited.
- Independent hybrid validation data must be reserved where feasible.

Assign these issues to the appropriate future audit phases, particularly Phase 0D.

### Technical limitations

- Protected AAAIM working tree states remain unverified because of Git ownership restrictions.
- Local tracking references may be stale.
- Some release and tag metadata remain incomplete.
- Rust and Cargo were not available on the inspected Windows PATH.
- WSL distributions, RAM and some toolchain details remain unverified.
- PathwayAnnotator code licensing and individual data-source redistribution terms require separate review.
- The companion project's final license and attribution arrangements remain unresolved.

Do not attempt to resolve these issues during Phase 0A.1.

If a finding is not cleared for public disclosure, preserve it in the local report and include a non-sensitive issue reference in the public project status.

## 7. Task D — Update repository entry points

Review the existing `README.md`.

Add a concise project description and links to:

- Master roadmap.
- Project status.
- Decision log.
- Development workflow.
- Phase reports.

Clearly state that the extension is under development.

Do not claim that GUI integration, hybrid annotation, benchmark results or installation commands already exist.

Review `.gitignore` and make only necessary, narrowly scoped additions to prevent accidental publication of:

- Credentials and environment files.
- Virtual environments.
- Model weights.
- Knowledge-base caches.
- Restricted benchmark artifacts.
- Local-only reports.
- Temporary execution outputs.
- Machine-specific configuration.

Do not use broad ignore patterns that would conceal intended source code, manifests or publishable results.

Do not add a project license during this phase. Licensing remains an explicit future decision.

## 8. Task E — Validate documentation and publication safety

Before committing:

1. Verify that the roadmap preserves the substantive content of v0.3.
2. Verify consistency between roadmap, project status, decisions and workflow.
3. Verify internal Markdown links.
4. Verify that Phase 0B is not marked as authorized.
5. Review the complete staged diff.
6. Confirm that no scientific code or protected artifacts are staged.
7. Check for credentials, secrets, private data, personal absolute paths and restricted results.
8. Confirm that no nested repositories, caches, model weights or large artifacts are staged.
9. Confirm that the publication-safe Phase 0A report preserves its scientific meaning and documented limitations.
10. Record any omitted or redacted material without exposing its contents.

If publication safety cannot be established, stop before pushing and report the issue.

## 9. Task F — Commit and push

Stage only the explicitly approved documentation and narrowly scoped repository entry-point changes.

Do not use indiscriminate staging commands such as `git add .`.

Create a documentation commit with a descriptive message, for example:

`docs: initialize AAAIM extension roadmap and phase audit records`

Push the authorized branch to:

`origin/phase/0a-documentation`

Independently verify that the remote branch SHA matches the intended local commit SHA.

Use a read-only remote reference query or the connected GitHub API.

Do not claim publication success unless the remote SHA is verified.

Do not merge the branch into main.

## 10. Task G — Phase 0A.1 report

Create:

`docs/reports/phase_0a_1_report.md`

Include:

- Starting repository state.
- Documentation files created or updated.
- Roadmap revision and substantive changes.
- Decisions recorded.
- Publication-safety review.
- Validation results.
- Remaining limitations.
- Acceptance checklist.
- Proposed next actions.

The report must be included in the published documentation branch.

Avoid circular commit references: the report does not need to contain the SHA of the commit that contains the report itself. Provide the final verified commit SHA in the agent conversation after publication.

If a report correction is required after the first push, create a scoped follow-up commit and verify the final remote branch SHA again.

## 11. Acceptance checklist

Report PASS, FAIL or UNVERIFIED for:

- Correct companion repository verified.
- Starting repository state verified.
- Dedicated documentation branch established.
- Master roadmap preserved and updated.
- Project status created.
- Decision log created.
- Development workflow created.
- Original execution prompts preserved.
- Phase 0A report preserved in publication-safe form.
- Phase 0A.1 report created.
- Scientific limitations preserved.
- Internal documentation links verified.
- Publication-safety checks completed.
- Only authorized files committed.
- Remote branch successfully pushed.
- Remote commit SHA independently verified.
- Main remains unchanged.
- Protected AAAIM repositories remain untouched by this task.
- No scientific workloads executed.
- No subsequent phase initiated.

## 12. Required response in the agent conversation

Do not paste the complete execution report into the conversation.

Instead, return a concise summary containing:

### Execution status

- Phase: 0A.1
- Status: Completed, partially completed or blocked
- Branch
- Starting commit SHA
- Final local commit SHA
- Verified remote commit SHA
- Working tree status

### GitHub review links

Provide direct commit-pinned links to:

- Final commit.
- Master roadmap.
- Project status.
- Decision log.
- Development workflow.
- Phase 0A report.
- Phase 0A.1 report.

Also provide a comparison link against the starting commit.

### Summary

Briefly describe:

- What was accomplished.
- Any deviations from the instructions.
- Failed or unverified acceptance criteria.
- Publication redactions or omissions.
- Remaining blockers.
- Proposed next phase.

## 13. Stop condition

Stop after publishing and verifying the documentation branch and returning the concise execution summary.

Await independent browser ChatGPT review and explicit approval.

Do not merge into main, begin Phase 0B, establish external engine checkouts, install dependencies or execute scientific workloads.