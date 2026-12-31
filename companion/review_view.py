"""GUI presentation rules for saved-output review.

These helpers do not mutate interchange documents. Candidate limiting is a
display rule only. Summary counts keep review decisions distinct from
annotations that have actually been applied to the model.
"""

from __future__ import annotations

from typing import Any, Mapping, Optional

DISPLAY_LIMIT = 5

SUMMARY_CATEGORIES = (
    "identified",
    "suggested",
    "abstained",
    "no_candidate",
    "excluded",
    "error",
)

IDENTIFIERS_ORG_PREFIX = {
    "CHEBI": "CHEBI",
    "UNIPROT": "uniprot",
    "NCBI": "ncbigene",
    "KEGG": "kegg.reaction",
    "GO": "GO",
    "RHEA": "RHEA",
    "PUBMED": "pubmed",
}


def identifiers_org_url(
    *,
    namespace: Optional[str] = None,
    accession: Optional[str] = None,
    term: Optional[str] = None,
    resource_uri: Optional[str] = None,
) -> Optional[str]:
    """Return an identifiers.org URL from a supplied URI or supported accession."""
    if resource_uri:
        return str(resource_uri)
    ns = (namespace or "").strip()
    acc = (accession or "").strip()
    if (not ns or not acc) and term and ":" in str(term):
        ns, acc = str(term).split(":", 1)
        ns, acc = ns.strip(), acc.strip()
    if not ns or not acc:
        return None
    prefix = IDENTIFIERS_ORG_PREFIX.get(ns.upper())
    if ns.upper() == "KEGG" and not acc.upper().startswith("R"):
        prefix = "kegg.compound"
    if not prefix:
        return None
    return f"https://identifiers.org/{prefix}:{acc}"


def current_decisions(document: Mapping[str, Any], element: Mapping[str, Any]) -> list[Mapping[str, Any]]:
    identity = element["identity"]
    decisions = []
    for decision in document.get("review_decisions") or []:
        target = decision.get("element") or {}
        if (
            target.get("sid") == identity.get("sid")
            and target.get("element_kind") == identity.get("element_kind")
            and decision.get("revision_status") == "current"
        ):
            decisions.append(decision)
    return decisions


def latest_proposal_state(
    document: Mapping[str, Any],
    element: Mapping[str, Any],
    proposal_id: str,
) -> Optional[str]:
    state = None
    for decision in current_decisions(document, element):
        if decision.get("proposal_id") == proposal_id:
            state = decision.get("state")
    return state


def rejected_proposals(document: Mapping[str, Any], element: Mapping[str, Any]) -> list[str]:
    rejected = []
    seen = set()
    for proposal in engine_proposals(element):
        proposal_id = str(proposal.get("proposal_id") or "")
        if not proposal_id or proposal_id in seen:
            continue
        seen.add(proposal_id)
        if latest_proposal_state(document, element, proposal_id) == "rejected":
            rejected.append(proposal_id)
    return rejected


def engine_proposals(element: Mapping[str, Any]) -> list[Mapping[str, Any]]:
    engine = element.get("engine_result") or {}
    return list(engine.get("recommendations") or []) + list(engine.get("alternatives") or [])


def display_candidates(
    document: Mapping[str, Any],
    element: Mapping[str, Any],
) -> list[dict[str, Any]]:
    """Return at most five GUI candidates without altering engine results.

    Rules:
    - Rejected proposals are omitted from Suggestions and listed separately.
    - If engine recommendations exist, include every non-rejected recommendation
      group first, even when a recommendation is not among the first five
      retrieval alternatives.
    - Fill remaining slots with non-rejected alternatives in existing order.
    - If the engine abstained or otherwise supplied no recommendation, show up
      to five alternatives and mark none as an engine-endorsed recommendation.
    - Complex component groups stay intact.
    - If non-rejected recommendations alone exceed five, keep all of those
      recommendation groups so component assertions are not split; alternatives
      are then omitted from the limited display.
    """
    engine = element.get("engine_result") or {}
    recommendations = [
        group
        for group in engine.get("recommendations") or []
        if latest_proposal_state(document, element, str(group.get("proposal_id") or ""))
        != "rejected"
    ]
    alternatives = [
        group
        for group in engine.get("alternatives") or []
        if latest_proposal_state(document, element, str(group.get("proposal_id") or ""))
        != "rejected"
    ]
    displayed: list[dict[str, Any]] = []
    if recommendations:
        for group in recommendations:
            displayed.append({"group": group, "endorsed": True})
        remaining = max(DISPLAY_LIMIT - len(displayed), 0)
        if len(recommendations) > DISPLAY_LIMIT:
            remaining = 0
        for group in alternatives[:remaining]:
            displayed.append({"group": group, "endorsed": False})
    else:
        for group in alternatives[:DISPLAY_LIMIT]:
            displayed.append({"group": group, "endorsed": False})
    return displayed


ANNOTATION_SOURCE_HELP = (
    "Existing model means a whole-entity biological identity already present in the "
    "imported model. AAAIM means proposals currently available for review. It does not "
    "mean an annotation has been applied to the model."
)


def available_aaaim_proposals(document: Mapping[str, Any], element: Mapping[str, Any]) -> bool:
    """Return True when a non-rejected AAAIM recommendation or alternative remains."""
    for proposal in engine_proposals(element):
        proposal_id = str(proposal.get("proposal_id") or "")
        if latest_proposal_state(document, element, proposal_id) != "rejected":
            return True
    return False


def annotation_source(document: Mapping[str, Any], element: Mapping[str, Any]) -> str:
    """Derive the Molecules Annotation source label.

    Provenance is independent of overview status. Existing model requires a
    whole-entity biological identity. AAAIM reports currently available
    proposals, not an annotation already applied to the model.
    """
    existing = identification_annotation(element) is not None
    aaaim = available_aaaim_proposals(document, element)
    if existing and aaaim:
        return "Existing model + AAAIM"
    if existing:
        return "Existing model"
    if aaaim:
        return "AAAIM"
    return "—"


def aaaim_details_message(
    document: Mapping[str, Any],
    element: Mapping[str, Any],
    *,
    imported: bool,
) -> Optional[str]:
    """Return the Details explanation when candidates are not being listed."""
    if imported and "engine_result" not in element:
        return "Annotation has not been run."
    status = (element.get("engine_result") or {}).get("status") or "unavailable"
    existing = identification_annotation(element) is not None
    if status == "abstention":
        return (
            "AAAIM abstained. Ranked alternatives, if supplied, are not "
            "engine-endorsed recommendations."
        )
    if status == "structural_exclusion":
        return "This element was structurally excluded. This is not a successful annotation."
    if status == "technical_failure":
        return "Annotation failed technically. No recommendation is available."
    if status == "unsupported":
        return "The saved result uses an unsupported status."
    if available_aaaim_proposals(document, element):
        return None
    if status == "unavailable" and not existing:
        return "No saved result is available for this element."
    if existing:
        return "No new candidates found. Existing model annotation retained."
    return "No new candidates found."


def identification_annotation(element: Mapping[str, Any]) -> Optional[Mapping[str, Any]]:
    """Mirror the frontend's whole-entity biological identity assertion check."""
    for annotation in element.get("existing_annotations") or []:
        def has_text(key: str) -> bool:
            value = annotation.get(key)
            return isinstance(value, str) and bool(value.strip())

        if (
            annotation.get("qualifier_kind", "biological") == "biological"
            and annotation.get("qualifier") == "is"
            and annotation.get("scope") == "whole_entity"
            and not any(has_text(key) for key in ("component_id", "component_name", "component_type"))
            and (has_text("term") or has_text("resource_uri")
                 or (has_text("namespace") and has_text("accession")))
        ):
            return annotation
    return None


def summary_category(document: Mapping[str, Any], element: Mapping[str, Any]) -> str:
    """Derive one mutually exclusive overview category.

    Existing whole-entity biological identity assertions make an element Identified. Review acceptance,
    rejection or manual editing does not, because this prototype does not apply
    annotations to the model.

    Otherwise the AAAIM engine status is mapped as:
    - recommendation_available -> suggested, unless every recommendation and
      alternative is currently rejected, in which case no_candidate
    - abstention -> abstained, even when ranked alternatives remain for review
    - no_candidate -> no_candidate
    - structural_exclusion -> excluded
    - technical_failure, unavailable, unsupported -> error

    Technical failure, unavailable and unsupported stay distinct on the
    element. The overview groups them as Error.
    """
    if identification_annotation(element) is not None:
        return "identified"
    status = (element.get("engine_result") or {}).get("status") or "unavailable"
    visible = display_candidates(document, element)
    if status == "recommendation_available":
        return "suggested" if visible else "no_candidate"
    if status == "abstention":
        return "abstained"
    if status == "no_candidate":
        return "no_candidate"
    if status == "structural_exclusion":
        return "excluded"
    return "error"


def summary_counts(document: Mapping[str, Any], element_kind: str) -> dict[str, int]:
    counts = {key: 0 for key in SUMMARY_CATEGORIES}
    total = 0
    for element in document.get("elements") or []:
        if (element.get("identity") or {}).get("element_kind") != element_kind:
            continue
        total += 1
        counts[summary_category(document, element)] += 1
    counts["total"] = total
    return counts


def filter_keeps(document: Mapping[str, Any], element: Mapping[str, Any], filter_name: str) -> bool:
    category = summary_category(document, element)
    if filter_name == "all":
        return True
    if filter_name == "review":
        return category == "suggested" or (
            category == "abstained" and bool(display_candidates(document, element))
        )
    if filter_name == "identified":
        return category == "identified"
    if filter_name == "nothing":
        return category != "identified" and not display_candidates(document, element)
    return True
