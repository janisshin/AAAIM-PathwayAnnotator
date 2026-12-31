# Development workflow

## Phase execution

1. The Scientific and Technical Reviewer designs the phase and prepares its execution prompt.
2. Project Maintainer authorizes and submits the prompt.
3. The Execution Agent reads the [roadmap](ROADMAP.md), [project status](PROJECT_STATUS.md), [decision log](DECISIONS.md), and relevant prior reports and prompts.
4. The agent executes within the authorized scope.
5. The agent saves the detailed report under [docs/reports](reports/).
6. When publication is authorized, the agent preserves the execution prompt under [docs/prompts](prompts/).
7. The agent updates project status and records newly approved decisions.
8. The agent reviews and commits completed, publication-safe checkpoints, including checkpoints with documented technical blockers.
9. The agent pushes each checkpoint to the designated development branch before requesting independent review.
10. The agent independently verifies that the remote branch SHA equals the intended local commit.
11. The agent returns a concise summary with commit-pinned GitHub links.
12. The Scientific and Technical Reviewer independently reviews the published commit and available artifacts.
13. The Project Maintainer and Scientific and Technical Reviewer assess the phase at the applicable integration gate. The Project Maintainer explicitly authorizes subsequent execution.

Gate approval controls phase closure and progression. Checkpoint publication precedes gate approval so reviewers can inspect the exact implementation, verification evidence and known blockers. Merging into `main` requires separate authorization.

Apply [D012](DECISIONS.md#d012-conserve-codex-usage) to each phase. Limit work to decisions that advance [D013’s GUI integration objective](DECISIONS.md#d013-aaaim-annotation-backbone-and-pathwayannotator-gui-integration), reuse accepted evidence and cleared fixtures, and seek Project Maintainer approval before substantial additional investigations. Preserve standalone AAAIM, its scientific behavior and protected repositories and artifacts.

## Reports and evidence

- Identify the phase, scope, inputs, methods, findings, evidence, limitations, and acceptance checklist. Use `PASS`, `FAIL`, or `UNVERIFIED` with evidence.
- Record exact source commit SHAs, repository-relative paths, commands, and relevant hashes. Label observations, inferences, and recommendations.
- Record failed tests, incomplete tasks, unexpected results, blockers, and deviations. State which clearance or access is needed to resolve outstanding items.
- Record independent approval only after it occurs. Read-only phases perform repository writes only through separately authorized documentation publication. Include report publication in the authorized scope of future write-enabled phases.

## Publication and review

Stage only approved paths and inspect the complete staged diff. Keep credentials, personal absolute paths, private data, restricted artifacts, large weights, machine-local caches and temporary results outside public Git. Use cleared manifests and hashes where appropriate, and describe omissions without revealing restricted content.

Push the authorized phase or feature branch without force. Use `git ls-remote --heads origin refs/heads/<branch>` or the connected GitHub API to verify the full remote SHA. Report the branch, exact SHA, commit and comparison links, scope, verification results, and any unpublished changes. Treat inaccessible review links and failed verification as review blockers. PRs, merges into `main`, visibility changes, tags, and releases require their applicable separate approvals.
