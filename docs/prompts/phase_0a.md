# Prompt 0A — Repository inventory and workspace isolation

## Phase 0A — Repository status update

The companion GitHub repository has already been created:

https://github.com/janisshin/AAAIM-PathwayAnnotator

This is the designated repository for the optional AAAIM extension.

The repository is public, its default branch is `main`, and it currently contains no committed project files.

Treat the repository's existence and designated role as established decisions. Do not recommend creating another repository.

For Phase 0A:

1. Verify the local workspace's relationship to this remote repository.
2. Inventory its local Git state, if a checkout exists.
3. Recommend how the roadmap and project documentation should be version-controlled.
4. Recommend a branch strategy for subsequent development.
5. Ensure the proposed workspace protects the existing `janisshin/AAAIM` repository and its scientific artifacts.

Phase 0A remains read-only. Do not initialize Git, clone the repository, create branches, commit files or push changes during this phase.

For subsequent authorized write-enabled phases, commit and push reviewable deliverables to dedicated branches in this companion repository and provide GitHub links for independent review.

Do not merge into `main` without explicit approval.

## 1. Required context and authorization

Read `docs/AAAIM_PathwayAnnotator_Roadmap_v0.3.md` in full before proceeding. If unavailable, stop and request its location. Treat the roadmap as project context, not authorization to execute later phases. If instructions conflict, stop and request clarification.

Project Maintainer has established the product goal: an optional AAAIM companion extension incorporating PathwayAnnotator's GUI. Comparative evaluation determines engine selection, defaults and whether hybrid methods add value. It does not reopen the product identity. Do not assume AAAIM is superior; report evidence of inferior or redundant functionality candidly. Hybrid development is conditional; GUI integration is the intended deliverable. Only Project Maintainer can approve changes to this goal.

Relevant repositories:
- https://github.com/sys-bio/AAAIM
- https://github.com/janisshin/AAAIM
- https://github.com/sys-bio/PathwayAnnotator
- https://sys-bio.github.io/PathwayAnnotator/

Project Maintainer reports permission from the PathwayAnnotator owner to integrate/adapt the project. Verify applicable licensing and attribution separately; do not infer upstream endorsement.

The preferred architecture is a separate companion repository, provisionally `janisshin/AAAIM-PathwayAnnotator`, for modularity, independent releases, dependency isolation and protection of existing research. The current editor workspace should be a documentation-only sibling folder outside the existing AAAIM repository. Verify this assumption. Exact workspace layout and packaging remain open technical decisions.

The roadmap requires future authorized write-enabled phases to commit and push reviewable deliverables to the approved companion repository. Phase 0A is expressly exempt: do not create a remote, commit, push or change repository visibility. In the workspace proposal, include a private-by-default companion remote, phase branches, remote SHA verification, GitHub review links, and a plan to verify browser ChatGPT access after repository creation. Identify publication exclusions and any access blockers without changing permissions or publishing anything.

## 2. Scope and mandatory restrictions

Phase 0A is read-only inventory and workspace planning. Do not begin algorithm analysis, benchmark execution or implementation. Inspect existing AAAIM repositories outside this workspace only in read-only mode.

- No source or documentation edits, directory creation, Git initialization, cloning, fetching into existing repositories, branch switches, worktree creation/removal, stash, reset, clean, rebase, merge, commits, pushes or PR changes.
- No dependency installation, upgrades, model or knowledge-base downloads, annotation runs, benchmarks or LLM inference.
- No copying, moving or regenerating protected scientific artifacts; no permission or ownership changes; no bypassing access restrictions.
- Use non-mutating inspection commands; suppress optional Git index writes where applicable. Remote metadata queries are allowed. Redact secrets and credentials. Avoid unrelated personal files.
- Report inaccessible resources and missing evidence; do not resolve them without authorization.

## 3. Task A — Local repository inventory

Locate the existing AAAIM checkout and associated worktrees, and check whether PathwayAnnotator is already present locally. For each relevant checkout report absolute path, branch/detached HEAD, exact commit SHA, redacted remotes, tracking branch, staged/unstaged changes, relevant untracked/ignored files, registered worktrees, relevant archival/release tags, and ahead/behind relative to local tracking references. Distinguish stale tracking refs from verified remote state. Identify unfinished work, unpublished changes and residual directories without cleaning them. Verify that the new workspace is outside protected repositories and is not inadvertently inside another Git worktree.

## 4. Task B — Remote repository inventory

For all three GitHub repositories, verify default branch and current SHA, latest release/tag if applicable, relevant active branches, license and file location, public/private status, and evidence of submodules or Git LFS. For AAAIM, identify relevant open PRs and manuscript, reaction annotation and case-study branches. Distinguish verified metadata from unavailable information. Do not create forks or clones.

## 5. Task C — Protected scientific artifact inventory

Identify locations and version references, where available, for:
- Species benchmark datasets/results; reaction training, validation and test partitions; model-family clustering manifests.
- 969-reaction validation set; historical 163-reaction selection experiment.
- Fine-tuned bi-encoder checkpoints; frozen retrieval configurations; archived rankings and evidence payloads.
- Reaction manuscript results; May–Sershen and Cook–Antotate artifacts; regression tests and CI; relevant private archives.

For each collection report purpose, local/remote path, commit/tag/manifest, tracked/untracked/ignored/external/archive status, protection requirement and potential reuse. Distinguish development datasets from potentially untouched test data; do not assume independence. Inspect only as much private data as required for inventory.

## 6. Task D — Computational environment

Inventory OS, WSL distributions, Python versions and existing relevant environments, dependency management, Rust/Cargo, Node/npm, GPU/VRAM, CUDA, RAM, free disk, Docker and relevant model/database caches. Distinguish verified installations from inferred requirements. Identify possible conflicts without resolving them or executing scientific workloads.

## 7. Task E — Workspace architecture

Evaluate the following options without reopening the established AAAIM extension identity:
- A: Dedicated AAAIM branch/worktree with separate PathwayAnnotator checkout.
- B: Separate AAAIM companion repository containing benchmark/integration code and independently pinned engine dependencies (preferred).
- C: Temporary independent benchmarking workspace, subsequently migrated into the companion repository if justified.

Compare isolation, reproducibility, benchmark convenience, dependency management, accidental modification risk, maintenance, hybrid development and GUI distribution. Recommend the best technical arrangement for Workstream A and explain any reason to depart from B. A temporary benchmarking arrangement does not change the product goal.

Provide a proposed directory tree grounded in actual paths. Consider docs, pinned external checkouts, benchmark scripts/manifests, separate environments, external caches and results, and future hybrid/integration code. Avoid tracking nested repositories, large weights, secrets or private data inadvertently. Prefer safe reuse of existing caches without modifying protected originals. Do not create any directories or initialize Git. Distinguish development repository architecture from eventual installation mechanism.

## 8. Task F — Version pinning

Propose recording exact engine commits, dependency lockfiles/toolchains, database/knowledge-base versions, model checkpoints and hashes, dataset manifests, evaluation configurations and hardware/environment metadata. Identify plausible AAAIM baseline commits and evidence needed to select one; do not choose solely by recency. Preserve frozen configurations and existing artifacts. Do not make final scientific baseline selections in this phase.

## 9. Required report

Return the report directly in the editor conversation, without writing files. Include:

A. Executive summary and blockers.
B. Local repository/worktree inventory.
C. Remote repository inventory and discrepancies.
D. Protected artifact inventory.
E. Computational environment inventory.
F. Workspace options comparison.
G. Recommended workspace, proposed directory tree and isolation strategy.
H. Version-pinning strategy and candidate baselines.
I. Risks, unresolved questions and decisions requiring approval.
J. Acceptance checklist (PASS / FAIL / UNVERIFIED with evidence): local repositories identified; worktrees inventoried; working states verified; remote states verified; protected artifacts identified; environment inventoried; options evaluated; isolated workspace recommended; version pinning proposed; product goal preserved; existing repositories unchanged; no files/directories modified or created; no branches/worktrees created; no dependencies installed; no scientific workloads executed.
K. Evidence: relevant commands, outputs, source paths, SHAs and URLs. Separate observations, inferences and recommendations. Report any unexpected side effects or deviations.
L. Proposed next actions: exact steps required to establish the recommended workspace after explicit approval. Do not execute them.

## 10. Stop condition

Stop after delivering the Phase 0A report. Do not advance to Phase 0B, establish the workspace, modify repositories, execute benchmarks or implement features. Await Project Maintainer's explicit approval and further instructions.
