"""Versioned AAAIM annotation interchange contract (1.0).

Simple JSON-serializable dictionaries. Optional fields that the source did
not supply are omitted. Review decisions are stored separately and never
mutate engine recommendations.
"""

from __future__ import annotations

import copy
import json
from typing import Any, Iterable, Mapping, MutableMapping, Optional

CONTRACT_VERSION = "1.0"

ENGINE_STATUSES = (
    "recommendation_available",
    "abstention",
    "no_candidate",
    "structural_exclusion",
    "unsupported",
    "technical_failure",
    "unavailable",
)

REVIEW_STATES = ("unreviewed", "accepted", "rejected", "manually_edited")
CHANGE_OPERATIONS = ("add", "remove", "replace")
ELEMENT_KINDS = ("species", "reaction", "compartment")


class ContractError(ValueError):
    """Raised when an interchange document or review decision is invalid."""


class RevisionMismatch(ContractError):
    """Raised when a review decision names a stale or mismatched revision."""


def element_identity(
    model_id: str,
    model_revision: str,
    element_kind: str,
    sid: str,
) -> dict[str, str]:
    if element_kind not in ELEMENT_KINDS:
        raise ContractError(f"unsupported element kind: {element_kind}")
    if not sid:
        raise ContractError("SBML SId is required for model element identity")
    return {
        "model_id": model_id,
        "model_revision": model_revision,
        "element_kind": element_kind,
        "sid": sid,
    }


def identity_key(identity: Mapping[str, Any]) -> tuple[str, str, str, str]:
    return (
        str(identity["model_id"]),
        str(identity["model_revision"]),
        str(identity["element_kind"]),
        str(identity["sid"]),
    )


def new_document(
    *,
    model_id: str,
    model_revision: str,
    run_id: str,
    elements: Optional[list[dict[str, Any]]] = None,
    configuration: Optional[Mapping[str, Any]] = None,
    provenance: Optional[Mapping[str, Any]] = None,
) -> dict[str, Any]:
    document: dict[str, Any] = {
        "contract_version": CONTRACT_VERSION,
        "model_id": model_id,
        "model_revision": model_revision,
        "run_id": run_id,
        "elements": list(elements or []),
        "review_decisions": [],
    }
    if configuration:
        document["configuration"] = dict(configuration)
    if provenance:
        document["provenance"] = dict(provenance)
    return document


def dumps(document: Mapping[str, Any]) -> str:
    validate_document(document)
    return json.dumps(document, indent=2, sort_keys=True, ensure_ascii=False) + "\n"


def loads(payload: str) -> dict[str, Any]:
    document = json.loads(payload)
    validate_document(document)
    return document


def validate_document(document: Mapping[str, Any]) -> None:
    required = ("contract_version", "model_id", "model_revision", "run_id", "elements")
    missing = [key for key in required if key not in document]
    if missing:
        raise ContractError(f"missing required fields: {', '.join(missing)}")
    if document["contract_version"] != CONTRACT_VERSION:
        raise ContractError(
            f"unsupported contract version: {document['contract_version']}"
        )
    if not isinstance(document["elements"], list):
        raise ContractError("elements must be a list")
    seen: set[tuple[str, str, str, str]] = set()
    for element in document["elements"]:
        identity = element.get("identity")
        if not isinstance(identity, Mapping):
            raise ContractError("each element requires an identity object")
        key = identity_key(identity)
        if key in seen:
            raise ContractError(f"duplicate element identity: {key}")
        seen.add(key)
        if identity.get("model_id") != document["model_id"]:
            raise ContractError("element model_id does not match document")
        if identity.get("model_revision") != document["model_revision"]:
            raise ContractError("element model_revision does not match document")
        engine = element.get("engine_result")
        if engine is not None:
            status = engine.get("status")
            if status not in ENGINE_STATUSES:
                raise ContractError(f"unsupported engine status: {status}")
    for decision in document.get("review_decisions") or []:
        _validate_decision_shape(decision)


def find_element(
    document: Mapping[str, Any],
    *,
    sid: str,
    element_kind: str,
) -> dict[str, Any]:
    for element in document["elements"]:
        identity = element["identity"]
        if identity["sid"] == sid and identity["element_kind"] == element_kind:
            return element
    raise ContractError(f"no {element_kind} with SId {sid}")


def record_review_decision(
    document: Mapping[str, Any],
    decision: Mapping[str, Any],
    *,
    flag_stale: bool = False,
) -> dict[str, Any]:
    """Return a copy with the review decision recorded.

    Engine recommendations on the original document are left unchanged.
    A mismatched model revision is rejected unless ``flag_stale`` is true,
    in which case the decision is stored with ``revision_status="stale"``.
    """
    validate_document(document)
    updated = copy.deepcopy(document)
    recorded = copy.deepcopy(dict(decision))
    _validate_decision_shape(recorded)

    expected_revision = document["model_revision"]
    decision_revision = recorded.get("model_revision")
    identity = recorded.get("element") or {}
    identity_revision = identity.get("model_revision")
    stale = (
        decision_revision != expected_revision
        or identity_revision != expected_revision
        or identity.get("model_id") != document["model_id"]
    )
    if stale:
        if not flag_stale:
            raise RevisionMismatch(
                "review decision model revision does not match the document"
            )
        recorded["revision_status"] = "stale"
    else:
        recorded["revision_status"] = "current"

    find_element(
        updated,
        sid=identity["sid"],
        element_kind=identity["element_kind"],
    )
    _assert_engine_result_unchanged(document, updated)
    updated.setdefault("review_decisions", []).append(recorded)
    _assert_engine_result_unchanged(document, updated)
    return updated


def existing_annotation_ids(element: Mapping[str, Any]) -> list[str]:
    ids: list[str] = []
    for annotation in element.get("existing_annotations") or []:
        term = annotation.get("annotation") or annotation.get("term") or ""
        if term:
            ids.append(str(term))
    return ids


def _validate_decision_shape(decision: Mapping[str, Any]) -> None:
    required = ("decision_id", "proposal_id", "element", "model_revision", "state")
    missing = [key for key in required if key not in decision]
    if missing:
        raise ContractError(f"review decision missing: {', '.join(missing)}")
    if decision["state"] not in REVIEW_STATES:
        raise ContractError(f"unsupported review state: {decision['state']}")
    identity = decision["element"]
    if not isinstance(identity, Mapping):
        raise ContractError("review decision element must be an identity object")
    identity_key(identity)
    change = decision.get("proposed_change")
    if change is not None:
        operation = change.get("operation")
        if operation not in CHANGE_OPERATIONS:
            raise ContractError(f"unsupported change operation: {operation}")
        if decision["state"] == "rejected" and operation == "remove":
            raise ContractError(
                "rejection must not imply removal of an existing annotation"
            )


def _assert_engine_result_unchanged(
    original: Mapping[str, Any],
    updated: Mapping[str, Any],
) -> None:
    original_results = {
        identity_key(element["identity"]): element.get("engine_result")
        for element in original["elements"]
    }
    updated_results = {
        identity_key(element["identity"]): element.get("engine_result")
        for element in updated["elements"]
    }
    if original_results != updated_results:
        raise ContractError("review decisions must not mutate engine recommendations")


def omit_empty(mapping: MutableMapping[str, Any], keys: Iterable[str]) -> None:
    for key in keys:
        value = mapping.get(key)
        if value in (None, "", [], {}):
            mapping.pop(key, None)
