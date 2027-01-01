"""Translate AAAIM saved species and reaction outputs into contract 1.2.

The adapter reads saved CSV/JSONL rows or equivalent dictionaries. It does
not import AAAIM, run inference, or parse SBML. Model structure comes from a
companion snapshot keyed by SBML SId.
"""

from __future__ import annotations

import csv
import json
from collections import defaultdict
from pathlib import Path
from typing import Any, Mapping, Optional, Sequence, Union

from .contract import CONTRACT_VERSION, ContractError, UnknownModelElement, element_identity, new_document

PathLike = Union[str, Path]

SPECIES_EXISTING_STATUSES = {"original only", "original and predicted"}
SPECIES_PREDICTED_STATUSES = {"predicted only", "original and predicted"}

REACTION_STATUS_MAP = {
    "selected": "recommendation_available",
    "abstained": "abstention",
    "exchange_skipped": "structural_exclusion",
    "planned": "unavailable",
    "input_error": "technical_failure",
    "resource_error": "technical_failure",
    "input_resource_error": "technical_failure",
    "provider_error": "technical_failure",
    "incomplete": "technical_failure",
    "empty_response": "technical_failure",
    "refusal": "technical_failure",
    "schema_invalid": "technical_failure",
    "evidence_noncompliant": "technical_failure",
}

EVIDENCE_DISPLAY_FIELDS = (
    "evidence_id",
    "kegg_id",
    "fused_rank",
    "fused_score",
    "bm25_rank",
    "trained_biencoder_rank",
    "name",
    "definition",
    "equation",
    "enzyme",
    "rclass",
    "brite",
)


def read_csv_rows(path: PathLike) -> list[dict[str, str]]:
    with Path(path).open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def read_json(path: PathLike) -> Any:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def read_jsonl(path: PathLike) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with Path(path).open(encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def translate_saved_outputs(
    *,
    model_snapshot: Mapping[str, Any],
    run_id: str,
    species_rows: Optional[Sequence[Mapping[str, Any]]] = None,
    reaction_rows: Optional[Sequence[Mapping[str, Any]]] = None,
    reaction_evidence: Optional[Sequence[Mapping[str, Any]]] = None,
    configuration: Optional[Mapping[str, Any]] = None,
    provenance: Optional[Mapping[str, Any]] = None,
) -> dict[str, Any]:
    model_id = str(model_snapshot["model_id"])
    model_revision = str(model_snapshot["model_revision"])
    elements: list[dict[str, Any]] = []

    for compartment in model_snapshot.get("compartments") or []:
        elements.append(
            _base_element(
                model_id,
                model_revision,
                "compartment",
                str(compartment["sid"]),
                display_name=_optional_text(compartment.get("name")),
            )
        )

    species_by_sid = {
        str(item["sid"]): dict(item) for item in model_snapshot.get("species") or []
    }
    reaction_by_sid = {
        str(item["sid"]): dict(item) for item in model_snapshot.get("reactions") or []
    }

    species_groups = _group_rows(species_rows or [], id_field="id")
    reaction_groups = _group_rows(reaction_rows or [], id_field="id")
    evidence_by_sid = _index_evidence(reaction_evidence or [])
    _reject_unknown_sids("species", species_groups, species_by_sid)
    _reject_unknown_sids("reaction", reaction_groups, reaction_by_sid)
    _reject_unknown_sids("reaction evidence", evidence_by_sid, reaction_by_sid)

    live_species = (provenance or {}).get("source") == "live_species"
    for sid, snapshot in species_by_sid.items():
        elements.append(
            _translate_species(
                model_id,
                model_revision,
                snapshot,
                species_groups.get(sid, []),
                live_ranking=live_species,
            )
        )

    for sid, snapshot in reaction_by_sid.items():
        elements.append(
            _translate_reaction(
                model_id,
                model_revision,
                snapshot,
                reaction_groups.get(sid, []),
                evidence_by_sid.get(sid),
            )
        )

    document_provenance = dict(provenance or {})
    document_provenance.setdefault("adapter", "saved_output")
    document_provenance.setdefault("source_pin_aaaim", "f3c98fd166759996c4831a9d5b73550f1326b512")
    if model_snapshot.get("synthetic"):
        document_provenance["synthetic_fixture"] = True

    document = new_document(
        model_id=model_id,
        model_revision=model_revision,
        run_id=run_id,
        elements=elements,
        configuration=configuration,
        provenance=document_provenance,
    )
    document["contract_version"] = CONTRACT_VERSION
    return document


def _translate_species(
    model_id: str,
    model_revision: str,
    snapshot: Mapping[str, Any],
    rows: Sequence[Mapping[str, Any]],
    *,
    live_ranking: bool = False,
) -> dict[str, Any]:
    sid = str(snapshot["sid"])
    element = _base_element(
        model_id,
        model_revision,
        "species",
        sid,
        display_name=_first_text(
            snapshot.get("name"),
            _row_value(rows[0], "display_name") if rows else None,
        ),
        compartment_sid=_optional_text(snapshot.get("compartment")),
    )
    classification = _classification(
        snapshot.get("entity_classification"),
        _row_value(rows[0], "type") if rows else None,
    )
    if classification is not None:
        element["entity_classification"] = classification

    existing = [_copy_existing(item) for item in snapshot.get("existing_annotations") or []]
    recommendations: list[dict[str, Any]] = []
    alternatives: list[dict[str, Any]] = []
    unmatched_components: list[dict[str, Any]] = []
    source_statuses: list[str] = []
    identity_statuses: list[str] = []
    comments: list[str] = []

    identity_groups: dict[tuple[str, str, str], dict[str, Any]] = {}

    for row in rows:
        source_status = _text(row.get("status"))
        if source_status:
            source_statuses.append(source_status)
        identity_status = _text(row.get("identity_status"))
        if identity_status:
            identity_statuses.append(identity_status)
        comment = _text(row.get("comment"))
        if comment:
            comments.append(comment)

        annotation_text = _text(row.get("annotation"))
        component_id = _text(row.get("component_id"))
        existing_row = source_status in SPECIES_EXISTING_STATUSES
        predicted_row = source_status in SPECIES_PREDICTED_STATUSES or (
            not source_status and bool(annotation_text)
        )

        if existing_row and annotation_text:
            existing.append(_species_annotation_record(row, origin="existing_model"))

        if not annotation_text:
            unmatched = {
                "source_status": source_status,
                "scope": "component" if component_id else "whole_entity",
            }
            if component_id:
                unmatched["component_id"] = component_id
                if _text(row.get("component_name")):
                    unmatched["component_name"] = _text(row.get("component_name"))
                if _text(row.get("component_type")):
                    unmatched["component_type"] = _text(row.get("component_type"))
            unmatched_components.append(unmatched)
            continue

        if not predicted_row and not existing_row:
            predicted_row = True

        if predicted_row:
            group_key = (
                component_id,
                _text(row.get("identity")) or annotation_text,
                _text(row.get("identity_rank")),
            )
            group = identity_groups.get(group_key)
            if group is None:
                group = _species_identity_group(row)
                identity_groups[group_key] = group
            group["annotations"].append(_species_candidate_annotation(row))

    ranking_provenance = _live_ranking_provenance(identity_groups.values()) if live_ranking else None
    retrieval_only = ranking_provenance == "retrieval"
    for group in identity_groups.values():
        rank = group.get("identity_rank")
        unresolved = group.get("identity_status") == "unresolved"
        selected = rank == 1 and not unresolved and not retrieval_only
        if selected:
            recommendations.append(group)
        else:
            alternatives.append(group)
    alternatives.sort(key=lambda group: (group.get("identity_rank") is None, group.get("identity_rank") or 0))

    element["existing_annotations"] = _dedupe_annotations(existing)
    engine: dict[str, Any] = {
        "status": _species_engine_status(
            rows,
            recommendations,
            alternatives,
            unmatched_components,
            identity_statuses,
        ),
        "recommendations": recommendations,
        "alternatives": alternatives,
    }
    if ranking_provenance:
        engine["ranking_provenance"] = ranking_provenance
    if retrieval_only and alternatives:
        engine["source_limitation"] = (
            "AAAIM returned retrieval-ranked species candidates. The species table "
            "does not record whether LLM ranking ran, so rank 1 is not treated as "
            "an LLM-endorsed recommendation."
        )
    if source_statuses:
        engine["source_statuses"] = list(dict.fromkeys(source_statuses))
    if identity_statuses:
        engine["identity_statuses"] = list(dict.fromkeys(identity_statuses))
    if unmatched_components:
        engine["unmatched"] = unmatched_components
    if comments:
        engine["comments"] = comments
    if not rows:
        engine["status"] = "unavailable"
        engine["source_limitation"] = (
            "No AAAIM species rows were supplied for this model element."
        )
    element["engine_result"] = engine
    return element


def _translate_reaction(
    model_id: str,
    model_revision: str,
    snapshot: Mapping[str, Any],
    rows: Sequence[Mapping[str, Any]],
    evidence: Optional[Mapping[str, Any]],
) -> dict[str, Any]:
    sid = str(snapshot["sid"])
    row = rows[0] if rows else {}
    element = _base_element(
        model_id,
        model_revision,
        "reaction",
        sid,
        display_name=_first_text(snapshot.get("name"), row.get("display_name")),
        compartment_sid=_optional_text(snapshot.get("compartment")),
    )
    if snapshot.get("reversible") is not None:
        element["reversible"] = bool(snapshot.get("reversible"))
    participants = snapshot.get("participants")
    if participants:
        element["participants"] = participants
    existing = [_copy_existing(item) for item in snapshot.get("existing_annotations") or []]
    element["existing_annotations"] = existing

    source_status = _text(row.get("status"))
    mapped = REACTION_STATUS_MAP.get(source_status)
    annotation_text = _text(row.get("annotation"))
    recommendations: list[dict[str, Any]] = []
    alternatives: list[dict[str, Any]] = []

    evidence_records = _display_evidence(evidence)
    selected_ids = _split_reaction_annotation(annotation_text)
    selected_set = set(selected_ids)

    if mapped == "recommendation_available" and selected_ids:
        rec_annotations = []
        for term in selected_ids:
            rec_annotations.append(
                _reaction_annotation(
                    term,
                    qualifier=_optional_text(row.get("qualifier")) or "is",
                    origin="engine_recommendation",
                )
            )
        recommendation = {
            "proposal_id": f"{sid}:reaction:selected",
            "annotations": rec_annotations,
            "origin": "aaaim",
        }
        selected_label = _evidence_label_for_terms(evidence_records, selected_ids)
        if selected_label:
            recommendation["label"] = selected_label
            for annotation in rec_annotations:
                annotation.setdefault("label", selected_label)
        provider_confidence = _optional_number(row.get("match_score"))
        if provider_confidence is not None:
            recommendation["provider_confidence"] = provider_confidence
            recommendation["confidence_kind"] = "provider"
            recommendation["calibrated_probability"] = False
        if _text(row.get("reasoning_summary")):
            recommendation["reasoning_summary"] = _text(row.get("reasoning_summary"))
        recommendations.append(recommendation)

    for record in evidence_records:
        kegg_id = _text(record.get("kegg_id"))
        term = f"KEGG:{kegg_id}" if kegg_id and not kegg_id.upper().startswith("KEGG:") else kegg_id
        if term in selected_set and mapped == "recommendation_available":
            continue
        candidate = {
            "proposal_id": f"{sid}:reaction:evidence:{record.get('evidence_id') or kegg_id}",
            "annotations": [
                _reaction_annotation(term, qualifier="is", origin="retrieval_evidence")
            ],
            "origin": "aaaim_retrieval",
        }
        if _text(record.get("name")):
            candidate["label"] = _text(record.get("name"))
            candidate["annotations"][0]["label"] = _text(record.get("name"))
        if record.get("fused_rank") is not None:
            candidate["retrieval_rank"] = record["fused_rank"]
        if record.get("fused_score") is not None:
            candidate["retrieval_score"] = record["fused_score"]
            candidate["score_kind"] = "retrieval"
        alternatives.append(candidate)

    if mapped is None:
        if source_status:
            mapped = "unsupported"
        elif not rows:
            mapped = "unavailable"
        elif not annotation_text:
            mapped = "no_candidate"
        else:
            mapped = "unsupported"

    engine: dict[str, Any] = {
        "status": mapped,
        "recommendations": recommendations,
        "alternatives": alternatives,
    }
    if source_status:
        engine["source_status"] = source_status
    if row.get("biological_abstain") not in (None, ""):
        engine["biological_abstain"] = _optional_bool(row.get("biological_abstain"))
    if _text(row.get("error")):
        engine["error"] = _text(row.get("error"))
    if _text(row.get("exclusion_reason")):
        engine["exclusion_reason"] = _text(row.get("exclusion_reason"))
    if evidence_records:
        engine["evidence"] = evidence_records
    if evidence and isinstance(evidence.get("source_provenance"), Mapping):
        engine["provenance"] = {
            key: evidence["source_provenance"][key]
            for key in evidence["source_provenance"]
            if key in {"sbml_sha256", "species_csv_sha256", "species_table_sha256", "species_contract"}
        }
    if evidence and evidence.get("method") is not None:
        engine.setdefault("provenance", {})["method"] = evidence.get("method")
    if mapped == "unsupported" and source_status:
        engine["source_limitation"] = (
            "AAAIM reaction status is not one of the mapped grounded statuses."
        )
    element["engine_result"] = engine
    return element


def _live_ranking_provenance(groups) -> str | None:
    """Classify live species ranking from AAAIM identity and retrieval ranks.

    AAAIM rewrites ``identity_rank`` after LLM ranking and keeps the original
    retrieval order in ``retrieval_identity_rank``. Matching ranks do not prove
    that ranking ran, because the default species workflow skips ranking when
    ``top_k <= n_return``. Differing ranks show that the returned order is no
    longer the retrieval order.
    """
    comparable = [
        group for group in groups
        if group.get("identity_rank") is not None and group.get("retrieval_identity_rank") is not None
    ]
    if not comparable:
        return None
    if any(group["identity_rank"] != group["retrieval_identity_rank"] for group in comparable):
        return "reordered"
    return "retrieval"


def _species_identity_group(row: Mapping[str, Any]) -> dict[str, Any]:
    sid = _text(row.get("id"))
    component_id = _text(row.get("component_id"))
    identity = _text(row.get("identity")) or _text(row.get("annotation"))
    rank = _optional_int(row.get("identity_rank"))
    scope = "component" if component_id else "whole_entity"
    group: dict[str, Any] = {
        "proposal_id": f"{sid}:species:{scope}:{component_id or 'entity'}:{identity}:{rank or 'unranked'}",
        "identity": identity,
        "scope": scope,
        "annotations": [],
        "origin": "aaaim",
    }
    if rank is not None:
        group["identity_rank"] = rank
    retrieval_identity_rank = _optional_int(row.get("retrieval_identity_rank"))
    if retrieval_identity_rank is not None:
        group["retrieval_identity_rank"] = retrieval_identity_rank
    if component_id:
        group["component_id"] = component_id
        if _text(row.get("component_name")):
            group["component_name"] = _text(row.get("component_name"))
        if _text(row.get("component_type")):
            group["component_type"] = _text(row.get("component_type"))
    if _text(row.get("identity_status")):
        group["identity_status"] = _text(row.get("identity_status"))
    if _text(row.get("identity_reason")):
        group["identity_reason"] = _text(row.get("identity_reason"))
    if _text(row.get("qualifier_status")):
        group["qualifier_status"] = _text(row.get("qualifier_status"))
    return group


def _species_candidate_annotation(row: Mapping[str, Any]) -> dict[str, Any]:
    record = _species_annotation_record(row, origin="engine_recommendation")
    rank = _optional_int(row.get("candidate_rank"))
    if rank is not None:
        record["candidate_rank"] = rank
    score = _optional_number(row.get("match_score"))
    if score is not None:
        record["retrieval_score"] = score
        record["score_kind"] = "retrieval"
        record["calibrated_probability"] = False
    if _text(row.get("tax_id")):
        record["tax_id"] = _text(row.get("tax_id"))
    if _text(row.get("update_annotation")):
        record["source_update_annotation"] = _text(row.get("update_annotation"))
    return record


def _species_annotation_record(row: Mapping[str, Any], *, origin: str) -> dict[str, Any]:
    annotation_text = _text(row.get("annotation"))
    namespace, accession = _split_term(annotation_text)
    component_id = _text(row.get("component_id"))
    record: dict[str, Any] = {
        "term": annotation_text,
        "origin": origin,
        "scope": "component" if component_id else "whole_entity",
    }
    if namespace:
        record["namespace"] = namespace
    if accession:
        record["accession"] = accession
    qualifier = _text(row.get("qualifier"))
    if qualifier:
        record["qualifier"] = qualifier
    if _text(row.get("annotation_label")):
        record["label"] = _text(row.get("annotation_label"))
    if component_id:
        record["component_id"] = component_id
        if _text(row.get("component_name")):
            record["component_name"] = _text(row.get("component_name"))
        if _text(row.get("component_type")):
            record["component_type"] = _text(row.get("component_type"))
    source_status = _text(row.get("status"))
    if source_status:
        record["source_status"] = source_status
    return record


def _species_engine_status(
    rows: Sequence[Mapping[str, Any]],
    recommendations: Sequence[Mapping[str, Any]],
    alternatives: Sequence[Mapping[str, Any]],
    unmatched: Sequence[Mapping[str, Any]],
    identity_statuses: Sequence[str],
) -> str:
    if not rows:
        return "unavailable"
    if recommendations:
        return "recommendation_available"
    if any(status == "unresolved" for status in identity_statuses):
        return "abstention"
    if alternatives:
        return "recommendation_available"
    if unmatched and not recommendations and not alternatives:
        return "no_candidate"
    predicted = [
        row
        for row in rows
        if _text(row.get("status")) in SPECIES_PREDICTED_STATUSES
        or _text(row.get("annotation"))
    ]
    if not predicted and unmatched:
        return "no_candidate"
    if not any(_text(row.get("annotation")) for row in rows):
        return "no_candidate"
    return "unavailable"


def _base_element(
    model_id: str,
    model_revision: str,
    kind: str,
    sid: str,
    *,
    display_name: Optional[str] = None,
    compartment_sid: Optional[str] = None,
) -> dict[str, Any]:
    element: dict[str, Any] = {
        "identity": element_identity(model_id, model_revision, kind, sid),
        "existing_annotations": [],
    }
    if display_name:
        element["display_name"] = display_name
    if compartment_sid:
        element["compartment_sid"] = compartment_sid
    return element


def _classification(*values: Any) -> Optional[str]:
    for value in values:
        text = _text(value).lower()
        if text in {"chemical", "protein", "gene", "complex", "unknown"}:
            return text
        if text and text not in {"auto", "species"}:
            return "unknown"
    return None


def _copy_existing(item: Mapping[str, Any]) -> dict[str, Any]:
    record = dict(item)
    record.setdefault("origin", "existing_model")
    record.setdefault("scope", "whole_entity")
    return record


def _dedupe_annotations(records: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    seen: set[tuple[Any, ...]] = set()
    unique: list[dict[str, Any]] = []
    for record in records:
        key = (
            record.get("term"),
            record.get("qualifier"),
            record.get("scope"),
            record.get("component_id"),
            record.get("origin"),
        )
        if key in seen:
            existing = next(item for item in unique if (
                item.get("term"),
                item.get("qualifier"),
                item.get("scope"),
                item.get("component_id"),
                item.get("origin"),
            ) == key)
            for field in ("label", "resource_uri", "namespace", "accession"):
                if not existing.get(field) and record.get(field):
                    existing[field] = record[field]
            continue
        seen.add(key)
        unique.append(dict(record))
    return unique


def _group_rows(
    rows: Sequence[Mapping[str, Any]],
    *,
    id_field: str,
) -> dict[str, list[Mapping[str, Any]]]:
    grouped: dict[str, list[Mapping[str, Any]]] = defaultdict(list)
    for row in rows:
        sid = _text(row.get(id_field))
        if not sid or sid == "Reason:":
            continue
        grouped[sid].append(row)
    return grouped


def _reject_unknown_sids(
    kind: str,
    observed: Mapping[str, Any],
    snapshot: Mapping[str, Any],
) -> None:
    unknown = sorted(sid for sid in observed if sid not in snapshot)
    if unknown:
        raise UnknownModelElement(
            f"{kind} records reference SIds absent from the model snapshot: "
            + ", ".join(unknown)
        )


def _index_evidence(
    records: Sequence[Mapping[str, Any]],
) -> dict[str, Mapping[str, Any]]:
    indexed: dict[str, Mapping[str, Any]] = {}
    for record in records:
        reaction_id = _text(record.get("reaction_id"))
        result_id = _text((record.get("result") or {}).get("id"))
        if reaction_id and result_id and reaction_id != result_id:
            raise ContractError(
                "reaction evidence reaction_id does not match result.id: "
                f"{reaction_id} != {result_id}"
            )
        sid = reaction_id or result_id
        if sid:
            indexed[sid] = record
    return indexed


def _display_evidence(evidence: Optional[Mapping[str, Any]]) -> list[dict[str, Any]]:
    if not evidence:
        return []
    display: list[dict[str, Any]] = []
    for raw in evidence.get("evidence") or []:
        item = {
            field: raw[field]
            for field in EVIDENCE_DISPLAY_FIELDS
            if field in raw and raw[field] not in (None, "")
        }
        if item:
            display.append(item)
    return display


def _evidence_label_for_terms(
    evidence_records: Sequence[Mapping[str, Any]],
    terms: Sequence[str],
) -> str:
    wanted = set()
    for term in terms:
        text = _text(term)
        wanted.add(text)
        if text.upper().startswith("KEGG:"):
            wanted.add(text.split(":", 1)[1])
        elif text:
            wanted.add(f"KEGG:{text}")
    for record in evidence_records:
        kegg_id = _text(record.get("kegg_id"))
        name = _text(record.get("name"))
        if name and kegg_id and (kegg_id in wanted or f"KEGG:{kegg_id}" in wanted):
            return name
    return ""


def _reaction_annotation(term: str, *, qualifier: str, origin: str) -> dict[str, Any]:
    namespace, accession = _split_term(term)
    record: dict[str, Any] = {
        "term": term,
        "origin": origin,
        "scope": "whole_entity",
        "qualifier": qualifier,
    }
    if namespace:
        record["namespace"] = namespace
    if accession:
        record["accession"] = accession
    return record


def _split_reaction_annotation(value: str) -> list[str]:
    if not value:
        return []
    parts = [part.strip() for part in value.replace(";", ",").split(",") if part.strip()]
    normalized = []
    for part in parts:
        if part.upper().startswith("KEGG:"):
            normalized.append("KEGG:" + part.split(":", 1)[1])
        elif part.startswith("R") and part[1:].isdigit():
            normalized.append(f"KEGG:{part}")
        else:
            normalized.append(part)
    return normalized


def _split_term(value: str) -> tuple[Optional[str], Optional[str]]:
    if not value:
        return None, None
    if ":" not in value:
        return None, value
    namespace, accession = value.split(":", 1)
    return namespace, accession or None


def _row_value(row: Mapping[str, Any], key: str) -> Any:
    return row.get(key)


def _text(value: Any) -> str:
    if value is None:
        return ""
    text = str(value).strip()
    if text.lower() in {"nan", "none", "null"}:
        return ""
    return text


def _optional_text(value: Any) -> Optional[str]:
    text = _text(value)
    return text or None


def _first_text(*values: Any) -> Optional[str]:
    for value in values:
        text = _optional_text(value)
        if text:
            return text
    return None


def _optional_number(value: Any) -> Optional[float]:
    text = _text(value)
    if not text:
        return None
    try:
        return float(text)
    except (TypeError, ValueError):
        return None


def _optional_int(value: Any) -> Optional[int]:
    number = _optional_number(value)
    if number is None:
        return None
    return int(number)


def _optional_bool(value: Any) -> Optional[bool]:
    if isinstance(value, bool):
        return value
    text = _text(value).lower()
    if text in {"true", "1"}:
        return True
    if text in {"false", "0"}:
        return False
    return None
