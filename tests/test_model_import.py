"""Read-only model projection and session replacement checks."""

from hashlib import sha256
from pathlib import Path

import pytest

from companion.bridge import ReviewSession, SessionConflict
from companion.contract import ContractError, find_element
from companion.model_import import ModelImportError, project_sbml


SOURCE = Path(__file__).resolve().parents[1] / "fixtures" / "synthetic_phase4a_model.xml"


def open_model(session, source, base):
    return session.open_model(
        source, session_id=base["session"]["id"], snapshot=str(base["session"]["snapshot"]),
    )


def test_sbml_projection_preserves_structure_identity_and_cvterms():
    source = SOURCE.read_bytes()
    document = project_sbml(source)
    by_id = {el["identity"]["sid"]: el for el in document["elements"]}
    assert set(by_id) == {"vessel", "S_IN", "S_OUT", "S_MOD", "R_IMPORT"}
    assert document["source_model_id"] == "import_fixture"
    assert document["model_revision"] == sha256(source).hexdigest()
    assert by_id["S_IN"]["identity"] == {
        "model_id": "import_fixture",
        "model_revision": document["model_revision"],
        "element_kind": "species",
        "sid": "S_IN",
    }
    assert by_id["S_IN"]["display_name"] == "Synthetic substrate"
    assert by_id["S_IN"]["compartment_id"] == "vessel"
    term = by_id["S_IN"]["existing_annotations"][0]
    assert (term["term"], term["resource_uri"], term["qualifier"]) == (
        "CHEBI:17234", "https://identifiers.org/CHEBI:17234", "is",
    )
    assert by_id["R_IMPORT"]["reversible"] is True
    assert by_id["R_IMPORT"]["participants"] == {
        "reactants": [{"sid": "S_IN", "stoichiometry": 2.5}],
        "products": [{"sid": "S_OUT", "stoichiometry": 1.0}],
        "modifiers": [{"sid": "S_MOD"}],
    }
    assert "run_id" not in document
    assert all("engine_result" not in el for el in document["elements"])


@pytest.mark.parametrize(
    ("replacement", "message"),
    [
        ((b'version="1">', b'version="1"'), "Could not read|Invalid"),
        ((b'<sbml ', b'<!DOCTYPE sbml><sbml '), "document types"),
        ((b'<sbml ', b'<sbml xmlns:fbc="http://www.sbml.org/sbml/level3/version1/fbc/version2" '), "extension packages"),
        ((b'species="S_IN"', b'species="missing"'), "Invalid"),
        ((b'stoichiometry="2.5" constant="true"', b'stoichiometry="2.5" constant="false"'), "Dynamic"),
    ],
)
def test_unsupported_or_invalid_inputs_preserve_previous_session(replacement, message):
    session = ReviewSession()
    source = SOURCE.read_bytes()
    previous = open_model(session, source, session.contract_payload())
    with pytest.raises(ModelImportError, match=message):
        open_model(session, source.replace(*replacement, 1), previous)
    assert session.contract_payload() == previous
    assert session.source_bytes == source


def test_replacement_rejects_stale_requests_and_drops_previous_results():
    session = ReviewSession()
    saved = session.contract_payload()
    gene = find_element(saved, sid="TP53", element_kind="species")
    decision = {
        "decision_id": "approve-first-gene",
        "proposal_id": gene["engine_result"]["recommendations"][0]["proposal_id"],
        "element": gene["identity"],
        "model_revision": saved["model_revision"],
        "run_id": saved["run_id"],
        "origin": "user_review",
        "state": "accepted",
    }
    reviewed = session.apply_review(decision, session_id=saved["session"]["id"])
    source = SOURCE.read_bytes()
    with pytest.raises(SessionConflict):
        open_model(session, source, saved)
    imported = open_model(session, source, reviewed)
    assert imported["session"]["mode"] == "imported"
    assert imported["session"]["id"] != saved["session"]["id"]
    assert imported["session"]["snapshot"] == reviewed["session"]["snapshot"] + 1
    assert imported["session"]["source_sha256"] == sha256(source).hexdigest()
    assert imported["review_decisions"] == []
    assert all("engine_result" not in element for element in imported["elements"])
    with pytest.raises(SessionConflict):
        session.apply_review(decision, session_id=saved["session"]["id"])
    with pytest.raises(ContractError, match="read-only"):
        session.apply_review(decision, session_id=imported["session"]["id"])

    second_source = source.replace(b"Synthetic substrate", b"Second substrate")
    second = open_model(session, second_source, imported)
    assert second["session"]["snapshot"] == imported["session"]["snapshot"] + 1
    assert second["session"]["id"] != imported["session"]["id"]
    assert second["model_id"] == imported["model_id"]
    assert second["model_revision"] != imported["model_revision"]
    assert find_element(second, sid="S_IN", element_kind="species")["display_name"] == "Second substrate"
    assert second["review_decisions"] == []
    assert session.source_bytes == second_source
    restarted = ReviewSession()
    assert restarted.contract_payload()["session"]["bridge_id"] != second["session"]["bridge_id"]
    with pytest.raises(SessionConflict):
        open_model(restarted, source, second)
