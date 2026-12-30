# Phase 0A — Repository inventory and workspace isolation

## A. Executive summary

Use the existing companion for Workstream A. It is a standalone repository outside both protected AAAIM checkouts. Its local and public `main` matched at `f8593c7483dbb64877b4c8c3985c979bbee340df`, containing `README.md` and `.gitignore`. The roadmap and prompt were untracked. The agent read roadmap v0.3 in full. The intended product is an optional AAAIM extension incorporating PathwayAnnotator’s GUI. Comparative evaluation determines engine selection and defaults. Hybrid development is conditional. [Companion initial commit](https://github.com/janisshin/AAAIM-PathwayAnnotator/commit/f8593c7483dbb64877b4c8c3985c979bbee340df)

Git ownership restrictions blocked the protected AAAIM status checks. Some release metadata and browser ChatGPT access were unverified during the inventory. The historical 4,379-reaction, 68-model corpus could not be reproduced from the available benchmark records. The reconstructed corpus has 5,816 reactions across 74 models. The 969-reaction validation set and 163-reaction selection pilot are development evidence.

## B. Local repositories and worktrees

The aliases below identify distinct physical checkouts.

| Checkout | Observed state | Worktrees |
| --- | --- | --- |
| `COMPANION` | `main` at `f8593c7483dbb64877b4c8c3985c979bbee340df`, tracking `origin/main` +0/−0, and independently matched GitHub. No staged or unstaged tracked changes. Two untracked Phase 0A inputs. No ignored entries, local tags, enclosing worktree or superproject detected in the scoped checks. | 1 |
| `AAAIM_FORK` | Protected research HEAD had no configured tracking branch. `origin` was the development fork and `upstream` was `sys-bio/AAAIM`. Local tracking refs for both default branches differed from current GitHub. | 22 linked worktrees, all present. These covered manuscript and case-study work, retrieval and query representation, Phase 3E integration, and three detached research snapshots. |
| `AAAIM_UPSTREAM` | `test/MODEL2507280001-reaction-review` at `27cfe4f243d658bb5fc9391a95ada90c11e42bbf`, matching the configured local `origin` tracking ref +0/−0. Local `main` and its tracking ref matched each other and differed from remote `main`. | 4 linked worktrees for Phase 2, Phase 3, Phase 3C and the error audit. Same-named local origin refs matched their HEADs. These branches had no configured upstreams. |

Both protected repositories refused Git status due to ownership. Readable refs, config and worktree registry entries supplied the inventory. Staged, unstaged, untracked, and ignored states, ancestry counts for unequal refs, and unpublished changes remain unverified. The Phase 3D query-representation worktree's configured local tracking ref was absent, but its archive tag resolved through GitHub. The fork also contained residual restore, test, consolidation, and synchronization directories outside the registry. Branch documentation recorded preserved ignored exports and caches and paused Phase 5 work. No standalone PathwayAnnotator checkout surfaced in the scoped search. Local-only worktree names, tips, and physical locations are retained in the original report.

## C. GitHub inventory

GitHub independently confirmed all four default branches and HEADs.

| Repository | Visibility and current `main` | License and release evidence |
|---|---|---|
| `janisshin/AAAIM-PathwayAnnotator` | Public, `f8593c7483dbb64877b4c8c3985c979bbee340df`. Only `main` was returned. | No license file in the initial tree. Latest remote tag or release unverified. [Commit](https://github.com/janisshin/AAAIM-PathwayAnnotator/commit/f8593c7483dbb64877b4c8c3985c979bbee340df) |
| `sys-bio/AAAIM` | Public, `fdbd0ab5d23809bb59b7e0cb4b0e77323a4eec2f`. | MIT in root `LICENSE`. GitHub marks `model2507280001-reaction-review` as Latest, at `27cfe4f243d658bb5fc9391a95ada90c11e42bbf`. It documents the portable Phase 3B encoder release asset. [Commit](https://github.com/sys-bio/AAAIM/commit/fdbd0ab5d23809bb59b7e0cb4b0e77323a4eec2f) · [License](https://github.com/sys-bio/AAAIM/blob/main/LICENSE) · [Release](https://github.com/sys-bio/AAAIM/releases/tag/model2507280001-reaction-review) |
| `janisshin/AAAIM` | Public, `5d4dfc3513a7175afe3123d386806d60263a7e31`. | MIT in root `LICENSE`. Seven named archival and benchmark tags resolved through GitHub, listed below. Latest release and tag ordering unverified. [Commit](https://github.com/janisshin/AAAIM/commit/5d4dfc3513a7175afe3123d386806d60263a7e31) · [License](https://github.com/janisshin/AAAIM/blob/main/LICENSE) · [Tags](https://github.com/janisshin/AAAIM/tags) |
| `sys-bio/PathwayAnnotator` | Public, `f3c4448ec78f5bad22b734b076f4e37ab62bd8bd`. Only `main` was returned. | Cargo declares `MIT OR Apache-2.0`; both root license files exist. The README documents app/report version 1.1.0. GitHub release metadata was unavailable, and lookups of `v1.1.0` and `v1.0.0` did not resolve. [Commit](https://github.com/sys-bio/PathwayAnnotator/commit/f3c4448ec78f5bad22b734b076f4e37ab62bd8bd) · [MIT](https://github.com/sys-bio/PathwayAnnotator/blob/main/LICENSE-MIT) · [Apache-2.0](https://github.com/sys-bio/PathwayAnnotator/blob/main/LICENSE-APACHE) · [App](https://sys-bio.github.io/PathwayAnnotator/) |

- Upstream open PRs returned by GitHub were #34 for Greek letters, subscripts, and superscripts, and #30 for macOS Finder metadata. The fork search returned zero open PRs. Relevant upstream branches include `codex/benchmark-phase-2`, `codex/benchmark-phase-3`, `codex/benchmark-phase-3c`, `stack/pr25-rrf-grounded-public-api`, `feature/iterative-rxn-identifier`, and `test/MODEL2507280001-reaction-review`. [PR #34](https://github.com/sys-bio/AAAIM/pull/34) · [PR #30](https://github.com/sys-bio/AAAIM/pull/30) · [Upstream branches](https://github.com/sys-bio/AAAIM/branches)
- Relevant fork branches returned include `analysis/manuscript-reaction-results-20261109`, `results/reaction-annotation-manuscript`, `results/phase-d1-publication`, `benchmark/cook-antotate-case-study`, `results/may-sershen-case-study`, and the Phase 3D and 3E integration lines. The local Phase 3D query-representation commit is verifiable through its archive tag. [Fork branches](https://github.com/janisshin/AAAIM/branches) · [Query representation archive](https://github.com/janisshin/AAAIM/tree/archive/phase3d-query-representation)
- Root `.gitmodules` checks returned no file on any default branch. The inspected default-branch `.gitattributes` files contain no LFS filters. The companion’s full two-file tree has neither submodules nor LFS pointers. Nested metadata and historical branches of the engine repositories were outside this check. [Upstream attributes](https://github.com/sys-bio/AAAIM/blob/main/.gitattributes) · [Fork attributes](https://github.com/janisshin/AAAIM/blob/main/.gitattributes) · [PathwayAnnotator attributes](https://github.com/sys-bio/PathwayAnnotator/blob/main/.gitattributes)
- PathwayAnnotator’s data snapshot declares separate terms for legacy BiGG data, BRIGHT data, ChEBI release 257, and the BioModels digest. Preserve applicable notices and cite the project and its technical report. Resolve which pack inputs can be redistributed before bundling the pack. Project Maintainer’s reported adaptation permission and upstream endorsement are separate matters. [Snapshot versions and notices](https://github.com/sys-bio/PathwayAnnotator/blob/main/data/snapshot/README.md) · [Project citation](https://github.com/sys-bio/PathwayAnnotator#introduction)

**Verified fork tag targets.** These are the resolved commit SHAs, rather than the annotated tag object IDs.

| Tag | Commit |
|---|---|
| `benchmark-phase1-v1` | `2129bc524ca1a20f6af6ed4bf114e1e471fdad3a` |
| `benchmark-phase2-v1` | `19580572a70c2c138290aa6da06697a7cef9d7f6` |
| `benchmark-phase3b-selected-epoch1` | `f1e9caa10a5ba221e243dcc36f58084022ad248f` |
| `cook-antotate-case-study-v1` | `08ce265162c70920047863dfc9b5858be8904510` |
| `archive/phase3d-may-sershen` | `10df2f388c3d7ce674171d00c63eeae0c177cda5` |
| `archive/phase3d-query-representation` | `b46a0a44c5ac15e231ee4a42a93b44fe0af46de2` |
| `archive/phase3d-final-implementation` | `e0afcf2eddf570f367c95d1f77a5a6a0cbf30d71` |

## D. Protected artifacts

Paths below are AAAIM repository-relative. The classifications come from public refs, manifests and ignore rules. A fresh per-file index audit was blocked by Git ownership. Private payloads and held-out cases were left unopened.

| Collection | Version and location evidence | Protection and reuse |
| --- | --- | --- |
| Species inputs and results | `benchmark/data/{species_annotations.csv,species_evidence.csv,species_evidence_summary.json,VERSION.json}` and `benchmark/manifest/model_registry.json`. Model files are in an ignored directory. | Match manifests before reusing Phase 2 evidence. The complete standalone species result and its independent split remained unverified. |
| Reaction corpus and model-family splits | `benchmark/data/{VERSION.json,model_clusters.csv,duplicate_groups.csv}` and `benchmark/phase3/{splits.csv,split_summary.json}`. Phase 2 source commit `19580572a70c2c138290aa6da06697a7cef9d7f6`. The 74-model reconstruction records 54 clusters and 3,497 training, 969 validation, and 1,350 test reactions. | Protect the potential test partition and verify lineage, independence, checkpoint exposure, knowledge-pack exposure, and family overlap. Investigate the discrepancy with the historical 4,379 reactions across 68 models in Phase 0D. |
| Validation and historical pilot | `benchmark/phase3d/validation/`, `benchmark/phase3/validation/`, and `benchmark/phase3/{pilot_sample.csv,pilot_summary.json,phase3c_validation/REPORT.md}`. | The 969 set informed configuration selection. The 163-reaction pilot was sampled from validation and oversampled failure strata. Both can support reproducibility and development. Neither serves as an untouched independent test set. |
| Bi-encoder weights and configs | `benchmark/dist/` has registry and restoration records and an ignored inference ZIP. `benchmark/phase3/phase3b_full/full_training_config.json` records the historical settings. The Phase 3D query-representation tag resolves to `b46a0a44c5ac15e231ee4a42a93b44fe0af46de2`. | Release documentation and the local record agree on selected epoch-1 ZIP SHA-256 `3412a3fa546347d8209ab62ca7ef55fb490e148b5f90c25cf33616328a0d0f53`. Archive bytes were not rehashed. Keep checkpoints and training state outside companion Git. [Upstream release](https://github.com/sys-bio/AAAIM/releases/tag/model2507280001-reaction-review) |
| Frozen rankings and evidence | `benchmark/phase3d/validation/` and `benchmark/phase3/phase3c_validation/` contain rankings, configurations, provenance, and evidence manifests. Cache paths match ignore rules. | Preserve exact retrieval configuration, serializers, tie-breaking and precision. The validation record distinguishes archived CUDA float16 and fresh CPU float32 ordering. |
| Reaction manuscript | `results/reaction-annotation-manuscript` identifies the published results branch. Results include methods provenance, checksums, tables, figures, and verification records. | Preserve frozen results and use cleared summaries or manifests for comparator provenance. [Results branch](https://github.com/janisshin/AAAIM/tree/results/reaction-annotation-manuscript) |
| May–Sershen and Cook–Antotate | These case studies have verified archive and case-study tags listed above. May–Sershen ablations are under `benchmark/case_studies/may_sershen_retrieval_ablation/`; the Cook files are under `benchmark/case_studies/cook_antotate/`. | Use approved regression fixtures and preserve original provenance. [May tag](https://github.com/janisshin/AAAIM/tree/archive/phase3d-may-sershen) · [Cook tag](https://github.com/janisshin/AAAIM/tree/cook-antotate-case-study-v1) |
| Tests, CI and private archives | Both AAAIM default branches publish reaction regression CI. External archives have manifests and verification records. The Phase 3D archive index describes exclusion of held-out and mixed benchmark payloads from its local copy. | Keep archives in their existing custody and use cleared manifests. [Upstream CI](https://github.com/sys-bio/AAAIM/blob/main/.github/workflows/reaction-regression.yml) · [Fork CI](https://github.com/janisshin/AAAIM/blob/main/.github/workflows/reaction-regression.yml) |

## E. Computational environment

| Component | Observed |
|---|---|
| OS and storage | Windows NT `10.0.26300.0`, display version `26H2`, registry build `26300.10251`. About 1.57 TiB was free. |
| Python and environment tools | Python 3.12.10 and 3.15.2 executables are present. AAAIM’s `aaaim`, `_phase3b_env`, and `_metabolm_env` record Python 3.12.10. Conda’s environment executable reports 3.15.1 in file metadata. Conda and `uv 0.13.8` are present. The `py` launcher reported no registered installations for the sandbox identity. |
| AAAIM packages | Installed distribution metadata in `aaaim` includes pip 25.0.1, Torch `2.7.1+cu128`, Transformers 5.17.0, Sentence Transformers 5.1.2, and libSBML 5.21.1. Imports and runtime compatibility were not exercised. |
| GPU and CUDA | NVIDIA GeForce RTX 3070, 8,192 MiB VRAM, driver 610.88. `nvidia-smi` reports CUDA UMD 13.3. `nvcc` was absent from PATH, and the installed CUDA toolkit is unverified. |
| WSL, RAM and Docker | WSL executable present, but distribution enumeration returned `E_ACCESSDENIED`. CIM denied the RAM query. Docker client 29.9.3 is installed. Its config was inaccessible and daemon status is unverified. |
| Rust, Cargo, Node and npm | Commands were absent from the inspected Windows PATH. Off-PATH and WSL installations are unverified. PathwayAnnotator documents Cargo, a Rust 2024 workspace, and Trunk plus the `wasm32-unknown-unknown` target for the GUI. Node/npm requirements are unverified. [Cargo manifest](https://github.com/sys-bio/PathwayAnnotator/blob/main/Cargo.toml) · [Build documentation](https://github.com/sys-bio/PathwayAnnotator#building-the-pack-and-running-the-benchmark) |
| Existing caches and resources | AAAIM has local ChEBI, KEGG, NCBI Gene and UniProt resources, benchmark candidate caches, and a local grounded-retrieval directory. Global model cache availability and the exact versions of several local database snapshots remain unverified. |

For reproducibility, budget for separate AAAIM Python 3.12 and PathwayAnnotator Rust/WASM toolchains. Establish CPU/GPU precision and VRAM requirements before scheduling runs. The existing validation notes document rank-order differences between historical CUDA float16 and a fresh CPU float32 diagnostic. [Validation reproducibility notes](https://github.com/janisshin/AAAIM/blob/archive/phase3d-may-sershen/benchmark/phase3d/validation/README.md#L34)

## F. Workspace options

| Option | Isolation and accidental modification | Reproducibility and benchmark convenience | Maintenance, hybrid development, and GUI distribution |
|---|---|---|---|
| **A. AAAIM branch/worktree plus PathwayAnnotator checkout** | Shares AAAIM’s Git metadata and puts new work adjacent to protected research. | Convenient for AAAIM imports and fixtures. Independent locks and output isolation still require explicit setup. | Useful for an approved upstream patch. Puts companion integration history and release work in the AAAIM repository. |
| **B. Existing companion repository with independently pinned engines** | Strong isolation with external engine checkouts, caches, and outputs. | One home for comparison harness, manifests, and review links. Engine pins and separate toolchains make runs reproducible across checkouts. | Supports adapters, conditional hybrid code, and a separately versioned GUI. Requires maintaining clear engine interfaces. |
| **C. Temporary independent benchmark workspace** | Strong physical isolation if it stays outside protected repos. | Convenient for a disposable reproduction, with extra effort to preserve provenance and migrate deliverables. | Useful if a historical replay requires a special directory layout. A temporary workspace adds migration work if used as the main development location. |

**Recommendation:** Choose B. Use a disposable external directory under B only if an approved replay needs historical paths. The verified companion checkout already provides a reviewable home for the benchmark and GUI work.

## G. Recommended layout and branch strategy

```text
project workspace
├── AAAIM_UPSTREAM/          protected
├── AAAIM_FORK/              protected
├── COMPANION/               existing standalone checkout
│   ├── docs/
│   ├── benchmark/
│   │   ├── scripts/
│   │   └── manifests/
│   ├── integration/
│   └── tests/
└── COMPANION_WORK/          proposed separate working directory
    ├── engines/
    ├── envs/
    ├── cache/
    └── results/
```

Use Option B with independently SHA-pinned engines and engine-specific environments. Keep caches, outputs and restricted data in external locations. Reference approved originals read-only and use scratch space when an engine writes. Version the roadmap and prompt/report history, publish dedicated phase branches, and verify the exact remote SHA. The original Phase 0A recommendation preferred private development subject to approval. The later Phase 0A.1 authorization keeps the companion public. Treat the installation strategy as a later release decision.

## H. Version pinning and candidate baselines

Record one manifest per approved run. Include the repository URL and full commit for each engine and harness, dependency lockfiles and toolchain versions, database file revisions and content hashes, checkpoint and tokenizer revisions, dataset and family-split manifest IDs, and evaluation settings. Record eligible denominators, preprocessing, retrieval and selection settings, precision, hardware, driver, and OS. For provider-backed configurations, also record the exact model identifier and request settings. Keep attribution and access requirements with each input record.

| Candidate | Evidence required before selection |
|---|---|
| AAAIM upstream `fdbd0ab5d23809bb59b7e0cb4b0e77323a4eec2f` | Candidate for the current public workflow. Check the exact default, documented grounded resources, output contract, and published regression evidence. [Upstream commit](https://github.com/sys-bio/AAAIM/commit/fdbd0ab5d23809bb59b7e0cb4b0e77323a4eec2f) |
| AAAIM fork `5d4dfc3513a7175afe3123d386806d60263a7e31` | Compare defaults, resource requirements, and behavior against upstream. Include it as a distinct baseline only if a verified difference matters to the benchmark. [Fork commit](https://github.com/janisshin/AAAIM/commit/5d4dfc3513a7175afe3123d386806d60263a7e31) |
| Phase 2 `19580572a70c2c138290aa6da06697a7cef9d7f6` and Phase 3B `f1e9caa10a5ba221e243dcc36f58084022ad248f` | Candidates for frozen rule-based and selected-encoder reproduction. Match dataset manifests, the encoder digest, ranking backend, and original eligibility criteria. [Phase 2 tag](https://github.com/janisshin/AAAIM/tree/benchmark-phase2-v1) · [Phase 3B tag](https://github.com/janisshin/AAAIM/tree/benchmark-phase3b-selected-epoch1) |
| Phase 3D `e0afcf2eddf570f367c95d1f77a5a6a0cbf30d71` and Phase 3E `b56ce477dc0af8855962a00bd80ddc0a7f8f4d41` | Candidates for archived retrieval and integration reproduction. Pair each with its exact frozen configuration and artifacts. Establish any overlap with the public workflow before adding both to the comparison. [Phase 3D archive](https://github.com/janisshin/AAAIM/tree/archive/phase3d-final-implementation) · [Phase 3E integration](https://github.com/janisshin/AAAIM/commit/b56ce477dc0af8855962a00bd80ddc0a7f8f4d41) |
| PathwayAnnotator `f3c4448ec78f5bad22b734b076f4e37ab62bd8bd` | Starting candidate. Pin `Cargo.lock`, toolchain, snapshot and pack hash, build command, and model exclusions. Establish the relationship among this commit, the deployed app, and the reported benchmark version. [PathwayAnnotator commit](https://github.com/sys-bio/PathwayAnnotator/commit/f3c4448ec78f5bad22b734b076f4e37ab62bd8bd) |

## I. Open decisions and risks

- **Visibility and review access.** Project Maintainer must decide whether to make the existing public companion private. The editor’s connected GitHub tool could read it. The separate web reader could not open the companion page, and browser ChatGPT’s connected-account access remains unverified.
- **Working state and unpublished research.** The local registries expose worktree HEADs and tracking refs. Ownership restrictions leave the protected checkouts’ working diffs and any unpublished commits unverified. Resolve this before relying on a local-only snapshot.
- **Data independence and baseline fit.** Resolve artifact lineage, model-family overlap, checkpoint exposure, and PathwayAnnotator knowledge-pack exposure before selecting test data. Carry the historical corpus discrepancy forward and reserve a genuinely locked hybrid test set if feasible.
- **Publication and attribution.** Decide the companion license, code and data attribution, and whether pack redistribution is permitted. Keep provider usage, archive restoration, benchmark execution, and any protected-repository changes subject to their phase approvals.

## J. Acceptance checklist

| Check | Result | Evidence |
|---|---|---|
| Local repositories identified | **PASS** | Companion, fork, and upstream paths verified. No PathwayAnnotator checkout surfaced in the scoped search. |
| Worktrees inventoried | **PASS** | One companion, 22 fork, and four upstream worktrees recorded. |
| Working states verified | **UNVERIFIED** | Companion verified twice. AAAIM status commands hit the ownership check. |
| Remote states verified | **UNVERIFIED** | Visibility, default HEADs, relevant branches, and open AAAIM PRs verified. Complete tag and release ordering remains unresolved. |
| Protected artifacts identified | **PASS** | Major collections, manifests, tags, archive roots, and test-set restrictions identified. Per-file index and payload verification remain open. |
| Environment inventoried | **UNVERIFIED** | OS, disk, GPU, Python and environment metadata verified. RAM, WSL distributions, Docker daemon, and off-PATH toolchains unresolved. |
| Options evaluated | **PASS** | A, B, and C compared. |
| Isolated workspace recommended | **PASS** | Existing companion plus external checkouts, environments, and outputs. |
| Version pinning proposed | **PASS** | Full-SHA candidate baselines, data and checkpoint provenance, and run metadata. |
| Product goal preserved | **PASS** | Optional AAAIM extension with PathwayAnnotator GUI. Hybrid work remains evidence-dependent. |
| Existing repositories unchanged by Phase 0A | **PASS** | Read-only operations. Companion status output matched before and after. Protected worktrees had no independent byte-for-byte comparison. |
| No files or directories modified or created | **PASS** | No workspace or repository writes issued. |
| No branches or worktrees created | **PASS** | Registry and ref inspection only. |
| No dependencies installed | **PASS** | File, executable, and version inspection only. |
| No scientific workloads executed | **PASS** | No annotation, benchmark, model loading, inference, or downloads. |

## K. Evidence and limitations

Companion evidence came from `git rev-parse --show-toplevel --git-dir --git-common-dir`, `git worktree list --porcelain`, `git status --porcelain=v2 --branch --untracked-files=all --ignored=matching`, and `git ls-tree -r HEAD`, with optional Git writes disabled. Protected repository registry evidence came from readable `HEAD`, loose refs, `packed-refs`, filtered config and linked worktree records. Direct Git status there failed on ownership.

The connected GitHub repository, branch, commit, PR and file queries established remote state independently of local tracking refs. Public pages supplied release and data snapshot documentation. Shell network access failed in the sandbox and some release metadata remained unavailable. Artifact findings derive from published refs and existing manifests. Independence of the test partition is an unresolved inference to assess, and the workspace layout is a recommendation.

Some directory listings encountered access denials in protected temporary test locations. No unexpected side effects were observed.

## L. Next actions proposed in Phase 0A

1. Obtain approval for visibility and publication scope. Establish a documentation branch and stage only cleared files.
2. Publish the authorized branch, independently verify its SHA, and provide commit and comparison links.
3. Verify browser ChatGPT can open the exact published commit and inspect an approved file.
4. After separate authorization, establish the external working directory, pinned engine checkouts and isolated toolchains. Record approved input paths and hashes before staging evaluation data.

Phase 0A stopped after reporting. Workspace setup and Phase 0B required separate authorization.

## Publication record

This public edition retains the substantive findings, verified public SHAs, evidence, limits and acceptance checklist. It generalizes personal paths, account or environment identifiers, local-only branch and worktree details, and private archive locations. It omits restricted or uncleared research details. The complete original is retained in ignored local storage outside the published Git tree. The [historical prompt](../prompts/phase_0a.md) preserves its original wording and pre-inventory repository-status update.

## Browser review after Phase 0A

This section records later review, separate from the agent’s original observations.

**Accepted for documentation and workspace planning, with outstanding verification items.** Project Maintainer approved the existing companion and Option B. Phase 0A.1 keeps the repository public and records browser ChatGPT’s repository-level access. Commit-level review follows publication.

Outstanding items include protected working states, stale tracking refs, incomplete release/tag coverage, toolchain and environment gaps, licensing and data rights, and the scientific provenance, dataset exposure and baseline questions carried forward in [project status](../PROJECT_STATUS.md#outstanding-verification). [Phase 0A.1 authorization](../prompts/phase_0a_1.md#1-authorization-and-context)
