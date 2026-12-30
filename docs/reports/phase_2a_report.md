# Phase 2A — Contract integrity corrections

[Authorization](../prompts/phase_2a.md) · [Phase 2 review](../reviews/phase_2_review.md) · [Contract specification](../interchange_contract.md) · [D012](../DECISIONS.md#d012-conserve-codex-usage)

## 1. Summary

Phase 2A corrected four contract-integrity issues identified by independent Phase 2 review. The interchange structure and AAAIM translation semantics are otherwise unchanged. Gate 2 is not approved. The historical Phase 2 report was not modified.

Starting references were verified: reviewed Phase 2 commit `3703acad368c1fe79e1e3c7142e3ebe48e3c1e74`; companion main `f8593c7483dbb64877b4c8c3985c979bbee340df`.

## 2. Corrections

| Issue | Correction | Location |
| --- | --- | --- |
| A. Proposal identity | Engine accept/reject decisions must reference an existing proposal on the named element. Accepted payloads may use only that proposal’s annotation terms. Manual edits do not require a fabricated engine proposal. Existing proposal identifiers are preserved. | `companion/contract.py` (`validate_review_decision`, `find_proposal`) |
| B. Annotation run identity | Review decisions require `run_id`. A mismatched run is rejected or explicitly flagged stale. Missing run identity is not treated as current. Existing stale-revision behavior is preserved. | `companion/contract.py` |
| C. Unknown model elements | The snapshot is authoritative. Unknown species, reaction or evidence SIds raise `UnknownModelElement`. Snapshot elements without results remain `unavailable`. | `companion/adapter.py` |
| D. Deserialization validation | `loads()` and `record_review_decision()` share `validate_review_decision()`. Supplied `revision_status` is recomputed. Stale decisions cannot claim current status. | `companion/contract.py` |

## 3. Tests

Command:

```text
py -3.12 -m pytest tests/test_interchange_contract.py -q
```

Result: **34 passed, 0 failed**. The original 22 tests were retained. Fixture-dependent review assertions were updated where proposal and run identity are now required. New tests cover the ten Phase 2A behaviors.

## 4. Contract version and compatibility

The contract version is **1.1**. Version 1.0 documents are not accepted. The revision is incompatible because review decisions now require `run_id`, engine-derived acceptance or rejection must own a real proposal, and missing run identity is rejected rather than treated as current. No migration framework was added. Candidate grouping, tied accessions, component rows, scores and existing annotations are unchanged.

## 5. Changed files

- `companion/contract.py`
- `companion/adapter.py`
- `fixtures/synthetic_phase2_review_contract.json`
- `tests/test_interchange_contract.py`
- `docs/reviews/phase_2_review.md`
- `docs/prompts/phase_2a.md`
- `docs/reports/phase_2a_report.md`
- `docs/interchange_contract.md`
- `docs/PROJECT_STATUS.md`
- `docs/ROADMAP.md`

## 6. Unresolved limitations

Phase 2 source-mapping limitations remain: species tables do not expose the grounded reaction failure taxonomy; the adapter does not parse SBML; rule-based reaction tables are not translated. Runtime GUI compatibility, live AAAIM integration and SBML export fidelity remain unverified. Gate 2 remains pending independent review of these corrections.

## 7. Acceptance checklist

| Criterion | Result |
| --- | --- |
| Phase 2 independent review findings recorded | PASS. [Review](../reviews/phase_2_review.md). |
| Proposal existence and ownership validated | PASS. |
| Engine-derived acceptance payloads bound to the referenced proposal | PASS. |
| Annotation run identity validated | PASS. |
| Unknown model element references handled safely | PASS. Unknown SIds raise a validation error. |
| Deserialization and review recording enforce consistent validation | PASS. Shared helper. |
| Stale decisions cannot be treated as current | PASS. |
| Manual editing remains supported | PASS. |
| Existing annotation and recommendation semantics preserved | PASS. |
| Existing and new contract tests passed | PASS. 34 passed. |
| Contract compatibility implications documented | PASS. Version 1.1. |
| D012, D013 and D014 preserved | PASS. |
| Authorized deliverables published | UNVERIFIED at report drafting. The handoff records publication. |
| Remote SHA independently verified | UNVERIFIED at report drafting. The handoff records the matched SHA. |
| Protected repositories preserved | PASS. Companion-only changes. |
| No unauthorized implementation performed | PASS. |
