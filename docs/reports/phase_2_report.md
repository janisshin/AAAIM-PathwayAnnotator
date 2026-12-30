# Phase 2 — AAAIM annotation interchange contract

[Authorization](../prompts/phase_2.md) · [D013](../DECISIONS.md#d013-aaaim-annotation-backbone-and-pathwayannotator-gui-integration) · [D014](../DECISIONS.md#d014-gui-integration-architecture) · [Phase 1 acceptance](../reviews/phase_1_review.md) · [Contract specification](../interchange_contract.md)

## 1. Summary

Phase 2 implemented interchange contract `1.0` and a saved-output adapter that translates AAAIM species recommendation rows and grounded reaction CSV/JSONL records into a JSON document for later GUI review. AAAIM remains the sole annotation engine. The adapter does not import AAAIM, parse SBML, call PathwayAnnotator, or run inference.

Starting references were verified before changes: companion `phase/1-gui-integration-design` and HEAD `e082a5023fadd525468e9f5d5b6df73a693a178b`; companion main `f8593c7483dbb64877b4c8c3985c979bbee340df`. Phase 1 acceptance, Gate 1 approval and D014 were recorded. The historical Phase 1 report was not modified.

## 2. Implemented contract and adapter

`companion/contract.py` defines a JSON-serializable document with model/session identity, model revision, run identifier, element identities (`model_id` + `model_revision` + element kind + SBML SId), existing annotations, engine results and a separate review ledger. Review recording copies the document, leaves engine recommendations unchanged, rejects a rejection that proposes annotation removal, and rejects or flags stale revisions.

`companion/adapter.py` reads saved CSV/JSON/JSONL or equivalent dictionaries. It maps pinned AAAIM field names rather than an idealized schema. Species identity groups preserve alternative identities, tied accessions that share an identity rank, and complex component rows. Reaction translation maps grounded statuses, selected KEGG annotations, retrieval evidence and provider confidence separately. Missing optional scores and classifications remain absent.

The implementation uses the Python standard library. Tests used the existing Python 3.12 pytest installation. AAAIM, pandas, libSBML, PathwayAnnotator resources and model weights were not installed or loaded.

## 3. Fixtures

All fixtures are synthetic and labeled as such under `fixtures/`.

| Coverage | Fixture evidence |
| --- | --- |
| Chemical species with existing annotation and tied/alternative identities | `GLC` |
| Existing-only chemical annotation | `LAC` |
| Gene and protein annotations | `TP53`, `P53` |
| Complex with component-level `hasPart` rows | `CPLX` |
| Missing optional retrieval score | `P53` |
| No candidate / unmatched species | `UNK` |
| Species identity-support abstention | `AMBIG` |
| Reaction recommendation, abstention, structural exclusion, technical failure | `R_HEX`, `R_UNK`, `R_EX`, `R_FAIL` |
| Contract-level review decisions, including a stale revision | `synthetic_phase2_review_contract.json` |

A small synthetic SBML file sketches the same model. The adapter consumes the companion snapshot, not an SBML parser.

## 4. Tests

Command:

```text
py -3.12 -m pytest tests/test_interchange_contract.py -q
```

Result: **22 passed, 0 failed**. No companion tests existed before this phase. The AAAIM test suite, SBML export and round-trip checks were not run.

## 5. Source mappings and limitations

Species mapping follows `species_recommendations_df` / saved species CSV columns at AAAIM `fdbd0ab5d23809bb59b7e0cb4b0e77323a4eec2f`, including later `identity_status` and `qualifier_status` fields. Reaction mapping follows grounded CSV statuses and display-ready evidence fields. Provider payloads are omitted.

Limitations:

- Species tables do not expose the grounded reaction failure taxonomy. Empty species rows are `no_candidate`.
- Empty species rows may carry placeholder `match_score=0.0`; that value is not treated as a candidate retrieval score.
- The adapter does not reconstruct SBML RDF or validate every qualifier/component combination.
- Rule-based reaction outputs and live `AnnotationResult` objects are not translated.
- Runtime GUI compatibility, live AAAIM integration and SBML export fidelity remain unverified.

## 6. Changed files

- `companion/__init__.py`
- `companion/contract.py`
- `companion/adapter.py`
- `fixtures/README.md`
- `fixtures/synthetic_phase2_model.xml`
- `fixtures/synthetic_phase2_model_snapshot.json`
- `fixtures/synthetic_phase2_species.csv`
- `fixtures/synthetic_phase2_reactions.csv`
- `fixtures/synthetic_phase2_reaction_evidence.jsonl`
- `fixtures/synthetic_phase2_review_contract.json`
- `tests/test_interchange_contract.py`
- `docs/interchange_contract.md`
- `docs/reviews/phase_1_review.md`
- `docs/DECISIONS.md`
- `docs/prompts/phase_2.md`
- `docs/reports/phase_2_report.md`
- `docs/PROJECT_STATUS.md`
- `docs/ROADMAP.md`

## 7. Outstanding Phase 3 considerations

Phase 3, if authorized, can load this contract into a saved-output review prototype. It should keep engine recommendations immutable, display component and nonchemical annotations, and treat retrieval scores as ranks rather than probabilities. Frontend extraction, the local service, live jobs and SBML export remain unauthorized.

## 8. Acceptance checklist

| Criterion | Result |
| --- | --- |
| Phase 1 independent acceptance recorded | PASS. [Review](../reviews/phase_1_review.md). |
| Gate 1 approval and D014 recorded | PASS. [D014](../DECISIONS.md#d014-gui-integration-architecture). |
| Versioned interchange contract implemented | PASS. Contract `1.0`. |
| Representative AAAIM species outputs translated | PASS. Synthetic AAAIM-shaped species rows. |
| Representative AAAIM reaction outputs translated | PASS. Synthetic grounded CSV/JSONL rows. |
| Stable model element identities preserved | PASS. Identity uses session, revision, kind and SId. |
| Nonchemical entity annotations supported | PASS. Gene, protein and complex fixtures. |
| Candidate, qualifier and component semantics preserved | PASS. Alternatives, tied accessions and `hasPart` components remain distinct. |
| Missing information represented honestly | PASS. Missing scores remain absent; no invented confidence. |
| Review decisions separated from engine predictions | PASS. Review recording does not mutate `engine_result`. |
| Model revision checks implemented | PASS. Stale revisions are rejected or flagged. |
| Focused automated tests passed | PASS. 22 passed. |
| No native PathwayAnnotator engine or pack dependency introduced | PASS. |
| No live inference performed | PASS. |
| D012 and D013 preserved | PASS. Targeted source inspection; AAAIM remains the sole engine. |
| Authorized deliverables published | UNVERIFIED at report drafting. The handoff records publication. |
| Remote SHA independently verified | UNVERIFIED at report drafting. The handoff records the matched SHA. |
| Protected repositories preserved | PASS. Companion-only changes; upstream AAAIM and PathwayAnnotator were not modified. |
