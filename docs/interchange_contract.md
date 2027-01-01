# AAAIM annotation interchange contract

**Version 1.2 · Phase 3 revision**

This specification defines the JSON document used to carry AAAIM saved-output results into the PathwayAnnotator-derived review workflow. AAAIM remains the sole computational annotation engine. The contract is independent of PathwayAnnotator’s native engine, knowledge pack, Rust/WASM build and live inference. [D013](DECISIONS.md#d013-aaaim-annotation-backbone-and-pathwayannotator-gui-integration) · [D014](DECISIONS.md#d014-gui-integration-architecture) · [Phase 2 report](reports/phase_2_report.md) · [Phase 2A report](reports/phase_2a_report.md) · [Phase 3 report](reports/phase_3_report.md)

## Contract version

Documents must set `contract_version` to `1.2`. Unknown versions are rejected.

Version `1.1` was an incompatible revision of `1.0`. Review decisions must carry `run_id`. Engine-derived acceptance or rejection must reference a proposal that belongs to the named element and current run. Missing run identity is not treated as current.

Version `1.2` is an incompatible revision of `1.1`. Engine-derived acceptance is constructed from the referenced proposal and must match the complete scientifically meaningful assertion: database namespace, accession or term, biological qualifier, whole-entity versus component scope, component identity, and the permitted `add` operation. Rejection must not authorize any model annotation change. Imported decisions must include a valid `revision_status`. No migration framework is provided.

## Required document fields

| Field | Semantics |
| --- | --- |
| `contract_version` | Interchange version, currently `1.2`. |
| `model_id` | Model or session identifier. |
| `model_revision` | Model revision or input fingerprint. Review decisions bind to this value. |
| `run_id` | Annotation run identifier. Review decisions bind to this value. |
| `elements` | Model elements keyed by stable identity, not list position. The companion snapshot is authoritative for membership. |

Optional document fields: `configuration`, `provenance`, `review_decisions`.

## Identity and revision rules

Each element identity contains `model_id`, `model_revision`, `element_kind` (`species`, `reaction` or `compartment`) and SBML `sid`. List positions and PathwayAnnotator pack-local identifiers are not biological model identity.

A review decision must name the same `model_id`, `model_revision` and `run_id` as the document and the referenced element. A stale or mismatched revision or run is rejected. Callers may instead record the decision with `revision_status` set to `stale`. A supplied `revision_status` is recomputed from the document and is not trusted on its own. Missing `run_id` is rejected.

The adapter rejects species rows, reaction rows or reaction evidence whose SIds are absent from the model snapshot. It does not create reviewable elements from annotation results. Snapshot elements without saved results remain present with unavailable engine status.

## Biological model elements

Species and reactions may include `display_name`, `compartment_sid` and, for reactions, `reversible` and `participants` with stoichiometry. Species may include `entity_classification`: `chemical`, `protein`, `gene`, `complex` or `unknown`. Missing or unavailable classifications are omitted. The adapter does not parse SBML and does not build a second biological model representation. Presentation structure is supplied as a companion snapshot keyed by SId.

## Existing annotations

`existing_annotations` are stored separately from AAAIM recommendations. Each annotation may include `term`, `namespace`, `accession`, `resource_uri`, `qualifier`, `label`, `origin`, `scope` (`whole_entity` or `component`) and optional component fields. A species may have zero, one or many existing annotations.

## AAAIM annotation results

`engine_result` records:

- `status` and, where supplied, the original AAAIM `source_status` or species `source_statuses`.
- `recommendations`: selected identity groups.
- `alternatives`: other candidate identity groups or reaction retrieval candidates.
- optional `evidence`, `comments`, `identity_statuses`, `unmatched`, `error`, `exclusion_reason` and `provenance`.

A recommendation or alternative is an identity group, not a flattened list of accessions. Groups may contain multiple annotation rows that share one AAAIM `identity` and `identity_rank`. Complex component rows keep `scope=component`, `component_id`, `component_name` and `component_type`. Component annotations are not promoted to whole-entity identity assertions.

An optional `label` may appear on a recommendation or alternative group and on its annotation rows. Species labels come from supplied `annotation_label` values. Reaction labels, when present, are copied from evidence associated with the exact recommended or alternative identifier. Missing labels are omitted. The adapter does not invent names or perform live database lookups.

The Phase 3 GUI revision added these optional reaction labels without changing contract version `1.2`. Readers that ignore unknown optional fields remain compatible. Documents without reaction labels remain valid.

Species `match_score` is stored as `retrieval_score` with `score_kind=retrieval` and `calibrated_probability=false`. Reaction evidence `fused_score` is likewise a retrieval score. Grounded reaction `match_score` is stored as `provider_confidence` with `confidence_kind=provider` and is not treated as a calibrated probability. Missing scores remain absent.

The adapter does not invent candidates, evidence, confidence, qualifiers or provenance.

## Annotation status

| Contract status | Typical source |
| --- | --- |
| `recommendation_available` | Species rows with predicted annotations that are not identity-unresolved; reaction `selected`. |
| `abstention` | Species `identity_status=unresolved`; reaction `abstained`. |
| `no_candidate` | Species rows with empty `annotation`. |
| `structural_exclusion` | Reaction `exchange_skipped`. |
| `unsupported` | Unmapped source status. |
| `technical_failure` | Grounded reaction input, resource, provider or schema failures. |
| `unavailable` | No rows supplied, or reaction `planned` dry-run rows. |

Where the species table does not distinguish no-candidate from other empty outcomes, the contract uses `no_candidate` and preserves the source fields rather than assigning a more specific reason.

## Review decisions

`review_decisions` are separate from engine results. States: `unreviewed`, `accepted`, `rejected`, `manually_edited`. A decision records `decision_id`, element identity, `model_revision`, `run_id` and optional `proposed_change` with operation `add`, `remove` or `replace`. Engine recommendations and alternatives keep the existing `proposal_id` values.

Engine-derived `accepted` or `rejected` decisions must reference a `proposal_id` that exists on the named element in the current document run. Current acceptance is constructed from that proposal when no payload is supplied. A supplied acceptance payload must match the proposal’s complete assertion, including namespace, accession or term, qualifier, scope, component identity and operation `add`. Acceptance cannot authorize removal or replacement. Rejection must not include a `proposed_change`. Manual edits remain possible without an engine `proposal_id` and stay distinguishable through `origin=user_manual_edit`.

Recording and deserialization share the same review validation. Recording a decision copies the document and leaves `engine_result` and existing annotations unchanged. Imported decisions must carry `revision_status` of `current` or `stale`; missing or invalid status is rejected rather than treated as current authorization. Stale decisions may be preserved only when explicitly marked stale after verification. This phase does not implement a persistent review database or SBML export.

Restoring a rejected suggestion records a later `unreviewed` decision for the same `proposal_id`. The latest current decision for that proposal determines whether it remains rejected. Restore does not mutate engine results or existing annotations.

## Source-output mapping

Pinned AAAIM revision: temporary fork pin `f3c98fd166759996c4831a9d5b73550f1326b512`. The previous production pin remains `fdbd0ab5d23809bb59b7e0cb4b0e77323a4eec2f` pending upstream integration.

Species saved rows / `species_recommendations_df` columns used when present: `id`, `type`, `display_name`, `component_id`, `component_name`, `component_type`, `annotation`, `annotation_label`, `identity`, `identity_rank`, `retrieval_identity_rank`, `candidate_rank`, `tax_id`, `match_score`, `status`, `update_annotation`, `qualifier`, `comment`, `identity_status`, `identity_reason`, `qualifier_status`. Rows with `id=Reason:` are ignored. `status` values `original only` and `original and predicted` contribute existing annotations. `update_annotation` is retained as a source suggestion, not GUI approval.

Grounded reaction CSV columns used when present: `id`, `display_name`, `annotation`, `qualifier`, `status`, `biological_abstain`, `error`, `exclusion_reason`, `match_score`, `reasoning_summary`. Evidence JSONL contributes display-ready retrieval fields (`evidence_id`, `kegg_id`, ranks, `fused_score`, names and related catalog fields). Provider payloads, raw responses and private logs are omitted.

## Known limitations

- The adapter translates saved dictionaries/CSV/JSONL. It does not execute AAAIM or parse SBML.
- Species outputs do not expose the grounded reaction failure taxonomy. Empty species rows remain `no_candidate`.
- Empty species rows may contain placeholder `match_score=0.0`; that placeholder is not treated as a candidate score.
- Not every qualifier or component combination has been exercised beyond the synthetic fixtures.
- Live species translation does not treat retrieval rank 1 as an LLM-endorsed recommendation when `identity_rank` still matches `retrieval_identity_rank`. Matching ranks cannot prove whether AAAIM skipped LLM ranking or ranked without reordering.
- Rule-based reaction tables, live `AnnotationResult` objects and SBML writers are outside this contract implementation.
- Runtime GUI compatibility of saved-output review is demonstrated by the Phase 3 prototype. Live integration and SBML export fidelity remain unverified.
- Complete assertion validation is implemented for prototype review actions. Actual SBML annotation application is not implemented.
