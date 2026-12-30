"""Focused Phase 2 interchange-contract tests.

Fixtures under fixtures/ are synthetic. These tests do not run AAAIM,
PathwayAnnotator, or SBML export.
"""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from companion.adapter import (  # noqa: E402
    read_csv_rows,
    read_json,
    read_jsonl,
    translate_saved_outputs,
)
from companion.contract import (  # noqa: E402
    CONTRACT_VERSION,
    ContractError,
    RevisionMismatch,
    RunMismatch,
    UnknownModelElement,
    dumps,
    find_element,
    loads,
    proposed_change_from_proposal,
    record_review_decision,
)

FIXTURES = ROOT / "fixtures"


@pytest.fixture(scope="module")
def translated():
    snapshot = read_json(FIXTURES / "synthetic_phase2_model_snapshot.json")
    return translate_saved_outputs(
        model_snapshot=snapshot,
        run_id="synthetic-phase2-run",
        species_rows=read_csv_rows(FIXTURES / "synthetic_phase2_species.csv"),
        reaction_rows=read_csv_rows(FIXTURES / "synthetic_phase2_reactions.csv"),
        reaction_evidence=read_jsonl(FIXTURES / "synthetic_phase2_reaction_evidence.jsonl"),
        configuration={"annotate": "both", "synthetic": True},
        provenance={"fixture": "synthetic_phase2"},
    )


def test_contract_version_and_identity(translated):
    assert translated["contract_version"] == CONTRACT_VERSION
    glucose = find_element(translated, sid="GLC", element_kind="species")
    assert glucose["identity"] == {
        "model_id": "synthetic_phase2",
        "model_revision": "sha256:synthetic-phase2-fixture-v1",
        "element_kind": "species",
        "sid": "GLC",
    }
    reaction = find_element(translated, sid="R_HEX", element_kind="reaction")
    assert reaction["participants"]["reactants"][0]["stoichiometry"] == 1
    assert reaction["compartment_sid"] if "compartment_sid" in reaction else True


def test_species_and_reaction_outputs_translate(translated):
    glucose = find_element(translated, sid="GLC", element_kind="species")
    assert glucose["engine_result"]["status"] == "recommendation_available"
    selected_terms = {
        annotation["term"]
        for group in glucose["engine_result"]["recommendations"]
        for annotation in group["annotations"]
    }
    assert "CHEBI:17234" in selected_terms
    reaction = find_element(translated, sid="R_HEX", element_kind="reaction")
    assert reaction["engine_result"]["status"] == "recommendation_available"
    assert reaction["engine_result"]["recommendations"][0]["annotations"][0]["term"] == "KEGG:R00299"


def test_round_trip_serialization(translated):
    restored = loads(dumps(translated))
    assert restored["model_revision"] == translated["model_revision"]
    glucose = find_element(restored, sid="GLC", element_kind="species")
    original = find_element(translated, sid="GLC", element_kind="species")
    assert glucose["engine_result"] == original["engine_result"]
    assert glucose["existing_annotations"] == original["existing_annotations"]
    reaction = find_element(restored, sid="R_HEX", element_kind="reaction")
    assert reaction["engine_result"]["evidence"]


def test_elements_matched_by_sid_not_list_position():
    snapshot = read_json(FIXTURES / "synthetic_phase2_model_snapshot.json")
    snapshot["species"] = list(reversed(snapshot["species"]))
    snapshot["reactions"] = list(reversed(snapshot["reactions"]))
    species_rows = list(reversed(read_csv_rows(FIXTURES / "synthetic_phase2_species.csv")))
    reaction_rows = list(reversed(read_csv_rows(FIXTURES / "synthetic_phase2_reactions.csv")))
    document = translate_saved_outputs(
        model_snapshot=snapshot,
        run_id="synthetic-phase2-run",
        species_rows=species_rows,
        reaction_rows=reaction_rows,
        reaction_evidence=read_jsonl(FIXTURES / "synthetic_phase2_reaction_evidence.jsonl"),
    )
    protein = find_element(document, sid="P53", element_kind="species")
    assert protein["display_name"] == "synthetic p53 protein"
    assert protein["engine_result"]["recommendations"][0]["annotations"][0]["accession"] == "P04637"
    failed = find_element(document, sid="R_FAIL", element_kind="reaction")
    assert failed["engine_result"]["status"] == "technical_failure"


@pytest.mark.parametrize(
    "sid,classification,namespace",
    [
        ("GLC", "chemical", "CHEBI"),
        ("TP53", "gene", "NCBI"),
        ("P53", "protein", "UNIPROT"),
        ("CPLX", "complex", "UNIPROT"),
    ],
)
def test_chemical_and_nonchemical_annotations(translated, sid, classification, namespace):
    element = find_element(translated, sid=sid, element_kind="species")
    assert element["entity_classification"] == classification
    groups = (
        element["engine_result"]["recommendations"]
        + element["engine_result"]["alternatives"]
    )
    namespaces = {
        annotation.get("namespace")
        for group in groups
        for annotation in group["annotations"]
    }
    assert namespace in namespaces


def test_alternative_identities_remain_distinct_from_complex_components(translated):
    glucose = find_element(translated, sid="GLC", element_kind="species")
    selected_identities = {group["identity"] for group in glucose["engine_result"]["recommendations"]}
    alternative_identities = {group["identity"] for group in glucose["engine_result"]["alternatives"]}
    assert "CHEBI:17234" in selected_identities
    assert "CHEBI:17925" in alternative_identities
    assert selected_identities.isdisjoint(alternative_identities)
    tied = [
        annotation["term"]
        for group in glucose["engine_result"]["recommendations"]
        for annotation in group["annotations"]
    ]
    assert set(tied) == {"CHEBI:17234", "CHEBI:4167"}

    complex_element = find_element(translated, sid="CPLX", element_kind="species")
    scopes = {
        group["scope"]
        for group in complex_element["engine_result"]["recommendations"]
        + complex_element["engine_result"]["alternatives"]
    }
    assert scopes == {"component"}
    component_ids = {
        group["component_id"]
        for group in complex_element["engine_result"]["recommendations"]
    }
    assert component_ids == {"cplx_A", "cplx_B"}
    for group in complex_element["engine_result"]["recommendations"]:
        for annotation in group["annotations"]:
            assert annotation["qualifier"] == "hasPart"
            assert annotation["scope"] == "component"


def test_qualifier_and_namespace_preserved(translated):
    gene = find_element(translated, sid="TP53", element_kind="species")
    annotation = gene["engine_result"]["recommendations"][0]["annotations"][0]
    assert annotation["namespace"] == "NCBI"
    assert annotation["accession"] == "7157"
    assert annotation["qualifier"] == "isVersionOf"
    lactate = find_element(translated, sid="LAC", element_kind="species")
    existing = lactate["existing_annotations"][0]
    assert existing["qualifier"] == "is"
    assert existing["resource_uri"] == "https://identifiers.org/CHEBI:24996"


def test_missing_optional_fields_remain_missing(translated):
    protein = find_element(translated, sid="P53", element_kind="species")
    annotation = protein["engine_result"]["recommendations"][0]["annotations"][0]
    assert "retrieval_score" not in annotation
    unmatched = find_element(translated, sid="UNK", element_kind="species")
    assert unmatched["engine_result"]["status"] == "no_candidate"
    assert unmatched["engine_result"]["recommendations"] == []
    assert "entity_classification" not in unmatched or unmatched.get("entity_classification") in {
        None,
        "chemical",
        "unknown",
    }


def test_retrieval_scores_are_not_converted_to_probabilities(translated):
    glucose = find_element(translated, sid="GLC", element_kind="species")
    for group in glucose["engine_result"]["recommendations"]:
        for annotation in group["annotations"]:
            assert annotation["retrieval_score"] == 0.91
            assert annotation["score_kind"] == "retrieval"
            assert annotation["calibrated_probability"] is False
            assert "probability" not in annotation
            assert "confidence" not in annotation
    reaction = find_element(translated, sid="R_HEX", element_kind="reaction")
    selected = reaction["engine_result"]["recommendations"][0]
    assert selected["provider_confidence"] == 0.71
    assert selected["confidence_kind"] == "provider"
    assert selected["calibrated_probability"] is False
    alternative = reaction["engine_result"]["alternatives"][0]
    assert alternative["score_kind"] == "retrieval"
    assert alternative["retrieval_score"] != selected["provider_confidence"]


@pytest.mark.parametrize(
    "sid,status,source_status",
    [
        ("R_HEX", "recommendation_available", "selected"),
        ("R_UNK", "abstention", "abstained"),
        ("R_EX", "structural_exclusion", "exchange_skipped"),
        ("R_FAIL", "technical_failure", "provider_error"),
        ("AMBIG", "abstention", None),
        ("UNK", "no_candidate", None),
    ],
)
def test_result_states_remain_distinguishable(translated, sid, status, source_status):
    kind = "reaction" if sid.startswith("R_") else "species"
    element = find_element(translated, sid=sid, element_kind=kind)
    assert element["engine_result"]["status"] == status
    if source_status:
        assert element["engine_result"]["source_status"] == source_status
    if sid == "AMBIG":
        assert "unresolved" in element["engine_result"]["identity_statuses"]
        assert element["engine_result"]["recommendations"] == []


def test_review_decisions_do_not_mutate_engine_recommendations(translated):
    original = copy.deepcopy(translated)
    reviews = read_json(FIXTURES / "synthetic_phase2_review_contract.json")
    updated = original
    for decision in reviews["decisions"]:
        if decision["decision_id"] == "rev-stale-glc":
            continue
        updated = record_review_decision(updated, decision)
    assert find_element(updated, sid="GLC", element_kind="species")["engine_result"] == find_element(
        original, sid="GLC", element_kind="species"
    )["engine_result"]
    edited = [item for item in updated["review_decisions"] if item["state"] == "manually_edited"]
    assert edited and edited[0]["origin"] == "user_manual_edit"
    assert original["review_decisions"] == []


def test_rejection_does_not_remove_existing_annotations(translated):
    reviews = read_json(FIXTURES / "synthetic_phase2_review_contract.json")
    rejection = next(item for item in reviews["decisions"] if item["decision_id"] == "rev-reject-glc")
    updated = record_review_decision(translated, rejection)
    glucose = find_element(updated, sid="GLC", element_kind="species")
    assert any(item["term"] == "CHEBI:17234" for item in glucose["existing_annotations"])
    assert glucose["existing_annotations"] == find_element(
        translated, sid="GLC", element_kind="species"
    )["existing_annotations"]
    lactate = find_element(updated, sid="LAC", element_kind="species")
    assert any(item["term"] == "CHEBI:24996" for item in lactate["existing_annotations"])
    with pytest.raises(Exception):
        bad = copy.deepcopy(rejection)
        bad["proposed_change"] = {"operation": "remove", "annotations": [{"term": "CHEBI:17234"}]}
        record_review_decision(translated, bad)


def test_stale_revision_is_rejected_or_flagged(translated):
    reviews = read_json(FIXTURES / "synthetic_phase2_review_contract.json")
    stale = next(item for item in reviews["decisions"] if item["decision_id"] == "rev-stale-glc")
    with pytest.raises(RevisionMismatch):
        record_review_decision(translated, stale)
    flagged = record_review_decision(translated, stale, flag_stale=True)
    recorded = flagged["review_decisions"][-1]
    assert recorded["revision_status"] == "stale"
    assert find_element(flagged, sid="GLC", element_kind="species")["engine_result"] == find_element(
        translated, sid="GLC", element_kind="species"
    )["engine_result"]


def test_acceptance_does_not_remove_unrelated_existing_annotations(translated):
    reviews = read_json(FIXTURES / "synthetic_phase2_review_contract.json")
    acceptance = next(item for item in reviews["decisions"] if item["decision_id"] == "rev-accept-glc")
    updated = record_review_decision(translated, acceptance)
    glucose = find_element(updated, sid="GLC", element_kind="species")
    assert any(item["term"] == "CHEBI:17234" for item in glucose["existing_annotations"])
    lactate = find_element(updated, sid="LAC", element_kind="species")
    assert any(item["term"] == "CHEBI:24996" for item in lactate["existing_annotations"])


def _decision(decision_id):
    reviews = read_json(FIXTURES / "synthetic_phase2_review_contract.json")
    return copy.deepcopy(
        next(item for item in reviews["decisions"] if item["decision_id"] == decision_id)
    )


def test_valid_engine_proposal_can_be_accepted_or_rejected(translated):
    accepted = record_review_decision(translated, _decision("rev-accept-glc"))
    rejected = record_review_decision(translated, _decision("rev-reject-glc"))
    assert accepted["review_decisions"][-1]["revision_status"] == "current"
    assert rejected["review_decisions"][-1]["state"] == "rejected"


def test_nonexistent_proposal_reference_is_rejected(translated):
    decision = _decision("rev-accept-glc")
    decision["proposal_id"] = "GLC:species:missing"
    with pytest.raises(ContractError):
        record_review_decision(translated, decision)


def test_proposal_from_another_element_is_rejected(translated):
    decision = _decision("rev-accept-glc")
    decision["proposal_id"] = "P53:species:whole_entity:entity:UNIPROT:P04637:1"
    with pytest.raises(ContractError):
        record_review_decision(translated, decision)


def test_accepted_proposal_cannot_authorize_unrelated_change(translated):
    decision = _decision("rev-accept-glc")
    decision["proposed_change"] = {
        "operation": "add",
        "annotations": [],
    }
    decision["proposed_change"]["annotations"] = [
        {
            "term": "UNIPROT:P04637",
            "namespace": "UNIPROT",
            "accession": "P04637",
            "qualifier": "is",
            "scope": "whole_entity",
        }
    ]
    with pytest.raises(ContractError):
        record_review_decision(translated, decision)


def test_review_decision_from_another_run_is_rejected_or_flagged(translated):
    decision = _decision("rev-accept-glc")
    decision["run_id"] = "older-annotation-run"
    with pytest.raises(RunMismatch):
        record_review_decision(translated, decision)
    flagged = record_review_decision(translated, decision, flag_stale=True)
    recorded = flagged["review_decisions"][-1]
    assert recorded["revision_status"] == "stale"
    assert recorded["run_id"] == "older-annotation-run"


@pytest.mark.parametrize("kind", ["species", "reaction", "evidence"])
def test_unknown_saved_output_sids_cannot_create_elements(kind):
    snapshot = read_json(FIXTURES / "synthetic_phase2_model_snapshot.json")
    species_rows = read_csv_rows(FIXTURES / "synthetic_phase2_species.csv")
    reaction_rows = read_csv_rows(FIXTURES / "synthetic_phase2_reactions.csv")
    evidence = read_jsonl(FIXTURES / "synthetic_phase2_reaction_evidence.jsonl")
    if kind == "species":
        species_rows = species_rows + [{"id": "NOT_IN_MODEL", "annotation": "CHEBI:1"}]
    elif kind == "reaction":
        reaction_rows = reaction_rows + [{"id": "R_UNKNOWN", "status": "selected"}]
    else:
        evidence = evidence + [{"reaction_id": "R_UNKNOWN", "result": {"id": "R_UNKNOWN"}}]
    with pytest.raises(UnknownModelElement):
        translate_saved_outputs(
            model_snapshot=snapshot,
            run_id="synthetic-phase2-run",
            species_rows=species_rows,
            reaction_rows=reaction_rows,
            reaction_evidence=evidence,
        )


def test_snapshot_elements_without_results_remain_unavailable():
    snapshot = read_json(FIXTURES / "synthetic_phase2_model_snapshot.json")
    document = translate_saved_outputs(
        model_snapshot=snapshot,
        run_id="synthetic-phase2-run",
    )
    glucose = find_element(document, sid="GLC", element_kind="species")
    reaction = find_element(document, sid="R_HEX", element_kind="reaction")
    assert glucose["engine_result"]["status"] == "unavailable"
    assert reaction["engine_result"]["status"] == "unavailable"
    assert {element["identity"]["sid"] for element in document["elements"]} >= {
        "c",
        "GLC",
        "LAC",
        "R_HEX",
    }


def test_deserialization_enforces_review_validation(translated):
    updated = record_review_decision(translated, _decision("rev-accept-glc"))
    restored = loads(dumps(updated))
    assert restored["review_decisions"][0]["proposal_id"] == updated["review_decisions"][0]["proposal_id"]

    broken = copy.deepcopy(updated)
    broken["review_decisions"][0]["proposal_id"] = "missing-proposal"
    with pytest.raises(ContractError):
        loads(json.dumps(broken))

    missing_run = copy.deepcopy(updated)
    missing_run["review_decisions"][0].pop("run_id")
    with pytest.raises(ContractError):
        loads(json.dumps(missing_run))


def test_imported_stale_decision_cannot_claim_current_status(translated):
    flagged = record_review_decision(
        translated, _decision("rev-stale-glc"), flag_stale=True
    )
    restored = loads(dumps(flagged))
    assert restored["review_decisions"][-1]["revision_status"] == "stale"

    forged = copy.deepcopy(flagged)
    forged["review_decisions"][-1]["revision_status"] = "current"
    with pytest.raises(ContractError):
        loads(json.dumps(forged))


def test_manual_edit_does_not_require_engine_proposal(translated):
    decision = _decision("rev-edit-p53")
    assert "proposal_id" not in decision
    updated = record_review_decision(translated, decision)
    recorded = updated["review_decisions"][-1]
    assert recorded["state"] == "manually_edited"
    assert recorded["origin"] == "user_manual_edit"
    assert recorded.get("proposal_id") in (None, "")
    protein = find_element(updated, sid="P53", element_kind="species")
    assert protein["engine_result"] == find_element(
        translated, sid="P53", element_kind="species"
    )["engine_result"]


def test_engine_acceptance_is_constructed_from_the_proposal(translated):
    decision = _decision("rev-accept-glc")
    assert "proposed_change" not in decision
    updated = record_review_decision(translated, decision)
    recorded = updated["review_decisions"][-1]
    glucose = find_element(translated, sid="GLC", element_kind="species")
    proposal = glucose["engine_result"]["recommendations"][0]
    assert recorded["proposal_id"] == proposal["proposal_id"]
    assert recorded["proposed_change"] == proposed_change_from_proposal(proposal)
    terms = {item["term"] for item in recorded["proposed_change"]["annotations"]}
    assert terms == {"CHEBI:17234", "CHEBI:4167"}
    for annotation in recorded["proposed_change"]["annotations"]:
        assert annotation["qualifier"] == "is"
        assert annotation["scope"] == "whole_entity"
        assert annotation["namespace"] == "CHEBI"
    assert glucose["engine_result"] == find_element(
        updated, sid="GLC", element_kind="species"
    )["engine_result"]
    assert glucose["existing_annotations"] == find_element(
        updated, sid="GLC", element_kind="species"
    )["existing_annotations"]


def test_acceptance_rejects_unauthorized_qualifier_or_component_changes(translated):
    decision = _decision("rev-accept-glc")
    glucose = find_element(translated, sid="GLC", element_kind="species")
    authorized = proposed_change_from_proposal(glucose["engine_result"]["recommendations"][0])
    wrong_qualifier = copy.deepcopy(authorized)
    wrong_qualifier["annotations"][0]["qualifier"] = "hasPart"
    decision["proposed_change"] = wrong_qualifier
    with pytest.raises(ContractError):
        record_review_decision(translated, decision)

    component_decision = copy.deepcopy(_decision("rev-accept-glc"))
    component_change = copy.deepcopy(authorized)
    component_change["annotations"][0]["scope"] = "component"
    component_change["annotations"][0]["component_id"] = "cplx_A"
    component_decision["proposed_change"] = component_change
    with pytest.raises(ContractError):
        record_review_decision(translated, component_decision)

    complex_element = find_element(translated, sid="CPLX", element_kind="species")
    component_proposal = next(
        group
        for group in complex_element["engine_result"]["recommendations"]
        if group.get("component_id") == "cplx_A"
    )
    accept_component = {
        "decision_id": "rev-accept-cplx-a",
        "proposal_id": component_proposal["proposal_id"],
        "element": complex_element["identity"],
        "model_revision": translated["model_revision"],
        "run_id": translated["run_id"],
        "state": "accepted",
        "origin": "user_review",
        "proposed_change": proposed_change_from_proposal(component_proposal),
    }
    accepted = record_review_decision(translated, accept_component)
    recorded = accepted["review_decisions"][-1]["proposed_change"]["annotations"][0]
    assert recorded["scope"] == "component"
    assert recorded["component_id"] == "cplx_A"
    assert recorded["qualifier"] == "hasPart"

    wrong_component = copy.deepcopy(accept_component)
    wrong_component["decision_id"] = "rev-accept-cplx-wrong-component"
    wrong_component["proposed_change"]["annotations"][0]["component_id"] = "cplx_B"
    with pytest.raises(ContractError):
        record_review_decision(translated, wrong_component)


def test_acceptance_cannot_authorize_removal_or_replacement(translated):
    glucose = find_element(translated, sid="GLC", element_kind="species")
    authorized = proposed_change_from_proposal(glucose["engine_result"]["recommendations"][0])
    for operation in ("remove", "replace"):
        decision = _decision("rev-accept-glc")
        decision["proposed_change"] = copy.deepcopy(authorized)
        decision["proposed_change"]["operation"] = operation
        with pytest.raises(ContractError):
            record_review_decision(translated, decision)


def test_rejection_cannot_authorize_any_annotation_change(translated):
    rejection = _decision("rev-reject-glc")
    rejection["proposed_change"] = {
        "operation": "add",
        "annotations": [{"term": "CHEBI:17234", "qualifier": "is", "scope": "whole_entity"}],
    }
    with pytest.raises(ContractError):
        record_review_decision(translated, rejection)


def test_imported_acceptance_cannot_bypass_assertion_validation(translated):
    updated = record_review_decision(translated, _decision("rev-accept-glc"))
    missing_change = copy.deepcopy(updated)
    missing_change["review_decisions"][0].pop("proposed_change")
    with pytest.raises(ContractError):
        loads(json.dumps(missing_change))

    tampered = copy.deepcopy(updated)
    tampered["review_decisions"][0]["proposed_change"]["annotations"][0]["qualifier"] = "hasPart"
    with pytest.raises(ContractError):
        loads(json.dumps(tampered))

    missing_status = copy.deepcopy(updated)
    missing_status["review_decisions"][0].pop("revision_status")
    with pytest.raises(ContractError):
        loads(json.dumps(missing_status))

    invalid_status = copy.deepcopy(updated)
    invalid_status["review_decisions"][0]["revision_status"] = "approved"
    with pytest.raises(ContractError):
        loads(json.dumps(invalid_status))


def test_stale_decision_cannot_bypass_assertion_or_identity_checks(translated):
    stale = _decision("rev-stale-glc")
    stale["proposed_change"] = {
        "operation": "remove",
        "annotations": [{"term": "CHEBI:17234", "qualifier": "is", "scope": "whole_entity"}],
    }
    with pytest.raises(ContractError):
        record_review_decision(translated, stale, flag_stale=True)

    stale_ok = record_review_decision(
        translated, _decision("rev-stale-glc"), flag_stale=True
    )
    recorded = stale_ok["review_decisions"][-1]
    assert recorded["revision_status"] == "stale"
    assert recorded.get("proposed_change") in (None, {})
    forged = copy.deepcopy(stale_ok)
    forged["review_decisions"][-1]["revision_status"] = "current"
    with pytest.raises(ContractError):
        loads(json.dumps(forged))

