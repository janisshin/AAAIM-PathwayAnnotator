# Phase 3 — GUI review prototype

[Authorization](../prompts/phase_3.md) · [Phase 2A review](../reviews/phase_2a_review.md) · [Contract specification](../interchange_contract.md) · [D012](../DECISIONS.md#d012-conserve-codex-usage) · [D014](../DECISIONS.md#d014-gui-integration-architecture)

## 1. Summary

Phase 3 implemented a minimal saved-output review prototype. The frontend consumes actual interchange-contract output produced by the existing Python adapter from the Phase 2 synthetic fixtures. AAAIM remains the sole computational annotation engine. PathwayAnnotator contributes presentation and curation patterns only. Gate 3 is not approved.

Starting references were verified: accepted Phase 2A commit `66a134926a0775b8442ca656f85d1891cf072a73`; companion main `f8593c7483dbb64877b4c8c3985c979bbee340df`. Phase 2A acceptance and Gate 2 approval are recorded in the [Phase 2A review](../reviews/phase_2a_review.md). Historical Phase 2 and Phase 2A reports were not modified.

## 2. Build prerequisites and commands

User-level tooling used for this prototype:

- Rust/Cargo `1.101.0` (`x86_64-pc-windows-gnu`)
- target `wasm32-unknown-unknown`
- Trunk `0.22.3`
- Python 3.12

```text
cd frontend
trunk build --release
cd ..
py -3.12 -m companion.bridge
```

Open `http://127.0.0.1:8765/`. The default MSVC Rust host could not link without Visual Studio Build Tools, so a user-level GNU toolchain and WinLibs linker were used. No system-wide Visual Studio install was performed. The AAAIM inference stack was not installed.

## 3. Selective PathwayAnnotator reuse

Pinned PathwayAnnotator revision: `f3c4448ec78f5bad22b734b076f4e37ab62bd8bd`. License: `MIT OR Apache-2.0`. Copyright (c) 2026 Herbert Sauro. Notices are in `frontend/LICENSE-MIT`, `frontend/LICENSE-APACHE` and `frontend/NOTICE.md`. This work is not an upstream endorsement.

| Companion path | Upstream source | Adaptation |
| --- | --- | --- |
| `frontend/style.css` | `crates/annot-app/style.css` | Visual language reused. Prototype notices and status presentation added. |
| `frontend/src/main.rs` | `crates/annot-app/src/views.rs` | Shell, species/reaction lists, equation, details, candidates and accept/reject/edit controls adapted. Native `Session` replaced by contract 1.2 data. |
| `frontend/index.html` | `crates/annot-app/index.html` | Trunk shell only. Knowledge-pack copy and GoatCounter analytics excluded. |

The complete original PathwayAnnotator application was not compiled. The knowledge pack and its datasets were not redistributed.

## 4. Excluded native dependencies

`frontend/Cargo.lock` and `cargo tree` contain Leptos, wasm-bindgen and related browser crates. They do not contain `annot-engine`, `annot-model`, `annot-online` or `kpack`. The prototype does not load `kpack.bin` or call online lookup services.

## 5. Prototype capabilities

A loopback Python bridge translates the existing synthetic snapshot, species CSV, reaction CSV and reaction evidence JSONL, then serves the resulting contract document and review operations on `127.0.0.1`. There are no live annotation endpoints, provider credentials or unrestricted filesystem access.

The interface shows model identity and a synthetic-results notice; species and reaction navigation; chemical, gene, protein and complex details; reaction equations; recommendations and alternatives; retrieval scores distinct from provider confidence; and distinct result statuses. Review controls accept or reject a proposal, accept an alternative, and record explicit manual add/remove/replace decisions. Review state is held for the active session. Engine recommendations and existing annotations are not mutated. SBML is not applied or exported.

## 6. Contract version

The contract is **1.2**. This is an incompatible revision of 1.1. Engine-derived acceptance is constructed from the referenced proposal and must match namespace, accession or term, qualifier, scope, component identity and operation `add`. Rejection cannot authorize any annotation change. Imported decisions must carry a valid `revision_status`. No migration framework was added.

## 7. Tests and smoke test

```text
py -3.12 -m pytest tests/test_interchange_contract.py tests/test_bridge.py -q
```

Result: **42 passed, 0 failed**. The previous contract tests were retained and updated for proposal-derived acceptance. New tests cover complete assertion validation, unauthorized qualifier or component changes, unauthorized removal or replacement through acceptance, rejection payloads, imported or stale bypass attempts, and preservation of recommendations and existing annotations.

The adapted frontend built successfully with Trunk. A browser smoke test against the loopback bridge verified:

1. The prototype opened.
2. Saved contract 1.2 results loaded from the adapter output.
3. Species and reaction navigation worked.
4. Chemical, gene and protein annotations displayed.
5. Complex components `cplx_A` and `cplx_B` remained distinguishable.
6. Recommendations and alternatives displayed.
7. Recommendation, abstention, no-candidate, structural-exclusion, technical-failure and unavailable statuses remained distinct.
8. Accept, reject and manual-edit controls recorded decisions.
9. Glucose review state remained available after navigating to other elements and tabs.
10. Existing lactate and glucose annotations and the original glucose recommendation remained present after review.
11. No PathwayAnnotator engine or pack was required.

Representative synthetic screenshots:

- [Species review](phase_3_screenshots/species-review.png)
- [Reaction review](phase_3_screenshots/reaction-review.png)
- [Complex components](phase_3_screenshots/complex-components.png)

## 8. Limitations and Phase 4 considerations

- The prototype uses synthetic saved results only. Live AAAIM integration is out of scope.
- Review state is in-memory for the active bridge session.
- Lactate is an existing-only synthetic species; the Phase 2 adapter reports its engine status as `unavailable` because no predicted recommendation is present.
- Existing-annotation display follows the adapter translation of the synthetic CSV, including rows marked `original and predicted`.
- No SBML import, annotation application or export was implemented.
- Cross-platform packaging, authentication and production service design remain later work.
- Complete assertion validation now protects prototype review actions. Actual export still requires a later authorized writer.

## 9. Changed files

- `companion/contract.py`
- `companion/adapter.py`
- `companion/bridge.py`
- `fixtures/synthetic_phase2_review_contract.json`
- `tests/test_interchange_contract.py`
- `tests/test_bridge.py`
- `frontend/` source, lockfile, licenses and notice
- `.gitignore`
- `docs/reviews/phase_2a_review.md`
- `docs/prompts/phase_3.md`
- `docs/reports/phase_3_report.md`
- `docs/reports/phase_3_screenshots/`
- `docs/PROJECT_STATUS.md`
- `docs/ROADMAP.md`
- `docs/interchange_contract.md`
- `README.md`

## 10. Acceptance checklist

| Criterion | Result |
| --- | --- |
| Phase 2A acceptance and Gate 2 approval recorded | PASS. [Review](../reviews/phase_2a_review.md). |
| Selective PathwayAnnotator frontend reuse implemented | PASS. |
| Source attribution and licensing preserved | PASS. [Notice](../../frontend/NOTICE.md). |
| Native annotation engine and knowledge pack excluded | PASS. |
| Frontend build successful | PASS. |
| Saved AAAIM interchange results loaded | PASS. Adapter output, not a hardcoded imitation. |
| Species and reaction navigation functional | PASS. |
| Chemical and nonchemical annotations represented | PASS. |
| Complex component relationships preserved | PASS. |
| Recommendations and alternatives displayed | PASS. |
| Result statuses and evidence displayed faithfully | PASS. Missing scores and evidence remain absent. |
| Acceptance, rejection and manual editing functional | PASS. |
| Complete engine-derived assertion validation implemented | PASS. Contract 1.2. |
| Review state separated from engine predictions | PASS. |
| Existing model annotations preserved | PASS. |
| Focused automated tests passed | PASS. 42 passed. |
| Runtime smoke test completed | PASS. |
| Representative screenshots captured | PASS. |
| D012, D013 and D014 preserved | PASS. |
| Authorized deliverables published | UNVERIFIED at report drafting. The handoff records publication. |
| Remote SHA independently verified | UNVERIFIED at report drafting. The handoff records the matched SHA. |
| Protected repositories preserved | PASS. Companion-only changes. |
| No unauthorized Phase 4 work performed | PASS. |
