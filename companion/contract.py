"""Versioned AAAIM annotation interchange contract (1.2).

Simple JSON-serializable dictionaries. Optional fields that the source did
not supply are omitted. Review decisions are stored separately and never
mutate engine recommendations.
"""

from __future__ import annotations

import copy
import json
from typing import Any, Iterable, Mapping, MutableMapping, Optional

CONTRACT_VERSION = "1.2"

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
ENGINE_REVIEW_STATES = ("accepted", "rejected")
CHANGE_OPERATIONS = ("add", "remove", "replace")
ELEMENT_KINDS = ("species", "reaction", "compartment")
REVISION_STATUSES = ("current", "stale")
ASSERTION_FIELDS = (
    "namespace",
    "accession",
    "term",
    "qualifier",
    "scope",
    "component_id",
)


class ContractError(ValueError):
    """Raised when an interchange document or review decision is invalid."""


class RevisionMismatch(ContractError):
    """Raised when a review decision names a stale or mismatched revision."""


class RunMismatch(ContractError):
    """Raised when a review decision names a different annotation run."""


class UnknownModelElement(ContractError):
    """Raised when saved outputs reference an SId absent from the snapshot."""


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
        _assert_unique_proposal_ids(element)
    for decision in document.get("review_decisions") or []:
        validate_review_decision(document, decision, importing=True)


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


def iter_engine_proposals(element: Mapping[str, Any]) -> Iterable[Mapping[str, Any]]:
    engine = element.get("engine_result") or {}
    for group in list(engine.get("recommendations") or []) + list(
        engine.get("alternatives") or []
    ):
        if group.get("proposal_id"):
            yield group


def find_proposal(
    document: Mapping[str, Any],
    *,
    sid: str,
    element_kind: str,
    proposal_id: str,
) -> Mapping[str, Any]:
    element = find_element(document, sid=sid, element_kind=element_kind)
    for proposal in iter_engine_proposals(element):
        if proposal.get("proposal_id") == proposal_id:
            return proposal
    raise ContractError(
        f"proposal {proposal_id} does not belong to {element_kind} {sid} "
        f"in run {document.get('run_id')}"
    )


def assertion_from_annotation(
    annotation: Mapping[str, Any],
    proposal: Optional[Mapping[str, Any]] = None,
) -> dict[str, Any]:
    """Return the scientifically meaningful fields of one annotation assertion."""
    record: dict[str, Any] = {}
    for field in ASSERTION_FIELDS:
        value = annotation.get(field)
        if value in (None, "") and proposal is not None and field in (
            "scope",
            "component_id",
        ):
            value = proposal.get(field)
        if value not in (None, ""):
            record[field] = value
    if "scope" not in record:
        record["scope"] = "whole_entity"
    if "term" not in record and record.get("namespace") and record.get("accession"):
        record["term"] = f"{record['namespace']}:{record['accession']}"
    return record


def proposed_change_from_proposal(proposal: Mapping[str, Any]) -> dict[str, Any]:
    """Construct the only change an engine-derived acceptance may authorize."""
    annotations = [
        assertion_from_annotation(annotation, proposal)
        for annotation in proposal.get("annotations") or []
    ]
    if not annotations:
        raise ContractError("engine proposal has no annotation assertion to accept")
    for annotation in annotations:
        if not annotation.get("term") and not (
            annotation.get("namespace") and annotation.get("accession")
        ):
            raise ContractError("engine proposal assertion is missing a database term")
    return {"operation": "add", "annotations": annotations}


def record_review_decision(
    document: Mapping[str, Any],
    decision: Mapping[str, Any],
    *,
    flag_stale: bool = False,
) -> dict[str, Any]:
    """Return a copy with the review decision recorded.

    Engine recommendations on the original document are left unchanged.
    A mismatched model revision or annotation run is rejected unless
    ``flag_stale`` is true, in which case the decision is stored with
    ``revision_status="stale"``.
    """
    validate_document(document)
    updated = copy.deepcopy(document)
    recorded = validate_review_decision(
        document,
        decision,
        importing=False,
        flag_stale=flag_stale,
    )
    _assert_engine_result_unchanged(document, updated)
    updated.setdefault("review_decisions", []).append(recorded)
    _assert_engine_result_unchanged(document, updated)
    validate_document(updated)
    return updated


def existing_annotation_ids(element: Mapping[str, Any]) -> list[str]:
    ids: list[str] = []
    for annotation in element.get("existing_annotations") or []:
        term = annotation.get("annotation") or annotation.get("term") or ""
        if term:
            ids.append(str(term))
    return ids


def validate_review_decision(
    document: Mapping[str, Any],
    decision: Mapping[str, Any],
    *,
    importing: bool = False,
    flag_stale: bool = False,
) -> dict[str, Any]:
    """Validate a review decision against document, element, run and proposal identity.

    The returned mapping is a copy whose ``revision_status`` is computed from
    the document. A supplied status is never trusted on its own. Engine-derived
    acceptance is bound to the authoritative proposal assertion.
    """
    recorded = copy.deepcopy(dict(decision))
    _validate_decision_shape(recorded, importing=importing)

    identity = recorded["element"]
    stale_revision = (
        recorded.get("model_revision") != document["model_revision"]
        or identity.get("model_revision") != document["model_revision"]
        or identity.get("model_id") != document["model_id"]
    )
    stale_run = recorded.get("run_id") != document["run_id"]
    stale = stale_revision or stale_run
    claimed = recorded.get("revision_status")

    if stale:
        if importing:
            if claimed != "stale":
                raise ContractError(
                    "stale review decision cannot be represented as current"
                )
        elif not flag_stale:
            if stale_revision:
                raise RevisionMismatch(
                    "review decision model revision does not match the document"
                )
            raise RunMismatch(
                "review decision annotation run does not match the document"
            )
        recorded["revision_status"] = "stale"
    else:
        if claimed == "stale":
            raise ContractError(
                "current review decision cannot be marked stale"
            )
        recorded["revision_status"] = "current"

    find_element(
        document,
        sid=identity["sid"],
        element_kind=identity["element_kind"],
    )

    proposal_id = recorded.get("proposal_id")
    state = recorded["state"]
    engine_derived = state in ENGINE_REVIEW_STATES
    if engine_derived and not proposal_id:
        raise ContractError(
            "engine-derived acceptance or rejection requires a proposal_id"
        )
    if state == "unreviewed" and proposal_id and recorded.get("origin") not in (
        None,
        "user_review",
    ):
        raise ContractError("restoring a suggestion must remain a user review action")

    proposal: Optional[Mapping[str, Any]] = None
    if proposal_id:
        try:
            proposal = find_proposal(
                document,
                sid=identity["sid"],
                element_kind=identity["element_kind"],
                proposal_id=str(proposal_id),
            )
        except ContractError:
            if recorded["revision_status"] == "current":
                raise
            # Historical decisions may refer to proposals from another run.
            proposal = None

    if state == "accepted":
        _bind_acceptance_to_proposal(
            recorded,
            proposal,
            importing=importing,
        )
    elif state == "rejected":
        if recorded.get("proposed_change") is not None:
            raise ContractError(
                "rejection must not authorize any model annotation change"
            )
    elif state == "manually_edited":
        if recorded.get("origin") != "user_manual_edit":
            raise ContractError(
                "manual edits must remain distinguishable from engine proposals"
            )
        if not recorded.get("proposed_change"):
            raise ContractError("manual edits must include an explicit proposed_change")

    return recorded


def _validate_decision_shape(
    decision: Mapping[str, Any],
    *,
    importing: bool,
) -> None:
    required = ("decision_id", "element", "model_revision", "run_id", "state")
    missing = [key for key in required if key not in decision]
    if missing:
        raise ContractError(f"review decision missing: {', '.join(missing)}")
    if not str(decision.get("run_id") or "").strip():
        raise ContractError("review decision run_id is required")
    if decision["state"] not in REVIEW_STATES:
        raise ContractError(f"unsupported review state: {decision['state']}")
    identity = decision["element"]
    if not isinstance(identity, Mapping):
        raise ContractError("review decision element must be an identity object")
    identity_key(identity)
    claimed = decision.get("revision_status")
    if importing:
        if claimed in (None, ""):
            raise ContractError("imported review decision is missing revision_status")
        if claimed not in REVISION_STATUSES:
            raise ContractError(f"invalid revision_status: {claimed}")
    elif claimed not in (None, "") and claimed not in REVISION_STATUSES:
        raise ContractError(f"invalid revision_status: {claimed}")
    change = decision.get("proposed_change")
    if change is not None:
        operation = change.get("operation")
        if operation not in CHANGE_OPERATIONS:
            raise ContractError(f"unsupported change operation: {operation}")
        if decision["state"] == "rejected":
            raise ContractError(
                "rejection must not authorize any model annotation change"
            )


def _bind_acceptance_to_proposal(
    recorded: MutableMapping[str, Any],
    proposal: Optional[Mapping[str, Any]],
    *,
    importing: bool,
) -> None:
    current = recorded.get("revision_status") == "current"
    if current:
        if proposal is None:
            raise ContractError(
                "engine-derived acceptance requires the referenced proposal"
            )
        authorized = proposed_change_from_proposal(proposal)
        supplied = recorded.get("proposed_change")
        if supplied is None:
            if importing:
                raise ContractError(
                    "current engine-derived acceptance is missing the proposal assertion"
                )
            recorded["proposed_change"] = authorized
            return
        recorded["proposed_change"] = copy.deepcopy(dict(supplied))
        _assert_acceptance_bound_to_proposal(recorded, proposal)
        return

    # Stale decisions cannot authorize current model changes. If a payload is
    # present and the proposal is still identifiable, the assertion must still
    # match that proposal.
    supplied = recorded.get("proposed_change")
    if supplied is None:
        return
    if supplied.get("operation") != "add":
        raise ContractError(
            "engine-derived acceptance may only authorize adding the referenced "
            "proposal; removal or replacement requires an explicit manual edit"
        )
    if proposal is not None:
        _assert_acceptance_bound_to_proposal(recorded, proposal)


def _assert_acceptance_bound_to_proposal(
    decision: Mapping[str, Any],
    proposal: Mapping[str, Any],
) -> None:
    change = decision.get("proposed_change")
    if not change:
        raise ContractError(
            "engine-derived acceptance must include the referenced proposal assertion"
        )
    operation = change.get("operation")
    if operation != "add":
        raise ContractError(
            "engine-derived acceptance may only authorize adding the referenced "
            "proposal; removal or replacement requires an explicit manual edit"
        )
    expected = [
        _assertion_key(item)
        for item in proposed_change_from_proposal(proposal)["annotations"]
    ]
    actual = [
        _assertion_key(assertion_from_annotation(annotation))
        for annotation in change.get("annotations") or []
    ]
    if not actual:
        raise ContractError(
            "engine-derived acceptance must include the referenced proposal assertion"
        )
    if sorted(actual) != sorted(expected):
        raise ContractError(
            "accepted engine proposal cannot authorize an unrelated annotation change"
        )


def _assertion_key(annotation: Mapping[str, Any]) -> tuple[str, ...]:
    record = assertion_from_annotation(annotation)
    return tuple(str(record.get(field) or "") for field in ASSERTION_FIELDS)


def _assert_unique_proposal_ids(element: Mapping[str, Any]) -> None:
    seen: set[str] = set()
    for proposal in iter_engine_proposals(element):
        proposal_id = str(proposal["proposal_id"])
        if proposal_id in seen:
            raise ContractError(f"duplicate proposal_id: {proposal_id}")
        seen.add(proposal_id)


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
    original_existing = {
        identity_key(element["identity"]): element.get("existing_annotations")
        for element in original["elements"]
    }
    updated_existing = {
        identity_key(element["identity"]): element.get("existing_annotations")
        for element in updated["elements"]
    }
    if original_existing != updated_existing:
        raise ContractError("review decisions must not mutate existing annotations")


def omit_empty(mapping: MutableMapping[str, Any], keys: Iterable[str]) -> None:
    for key in keys:
        value = mapping.get(key)
        if value in (None, "", [], {}):
            mapping.pop(key, None)
