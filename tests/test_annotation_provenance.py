"""Presentation rules for annotation provenance, separate from overview status."""

from __future__ import annotations

import copy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from companion.adapter import (  # noqa: E402
    read_csv_rows,
    read_json,
    read_jsonl,
    translate_saved_outputs,
)
from companion.bridge import ReviewSession  # noqa: E402
from companion.contract import find_element, record_review_decision  # noqa: E402
from companion.review_view import (  # noqa: E402
    aaaim_details_message,
    annotation_source,
    summary_category,
)

FIXTURES = ROOT / "fixtures"
IMPORT_MODEL = FIXTURES / "synthetic_phase4a_model.xml"


def translated():
    snapshot = read_json(FIXTURES / "synthetic_phase2_model_snapshot.json")
    return translate_saved_outputs(
        model_snapshot=snapshot,
        run_id="synthetic-phase2-run",
        species_rows=read_csv_rows(FIXTURES / "synthetic_phase2_species.csv"),
        reaction_rows=read_csv_rows(FIXTURES / "synthetic_phase2_reactions.csv"),
        reaction_evidence=read_jsonl(FIXTURES / "synthetic_phase2_reaction_evidence.jsonl"),
    )


def imported_session():
    session = ReviewSession()
    before = session.contract_payload()["session"]
    imported = session.open_model(
        IMPORT_MODEL.read_bytes(), session_id=before["id"], snapshot=str(before["snapshot"]),
    )
    return session, imported


def test_existing_whole_entity_annotation_before_inference():
    session, imported = imported_session()
    try:
        glucose = find_element(imported, sid="S_IN", element_kind="species")
        unmatched = find_element(imported, sid="S_OUT", element_kind="species")
        assert "engine_result" not in glucose
        assert summary_category(imported, glucose) == "identified"
        assert annotation_source(imported, glucose) == "Existing model"
        assert aaaim_details_message(imported, glucose, imported=True) == "Annotation has not been run."
        assert annotation_source(imported, unmatched) == "—"
        assert aaaim_details_message(imported, unmatched, imported=True) == "Annotation has not been run."
        assert session.source_bytes == IMPORT_MODEL.read_bytes()
    finally:
        session.shutdown_species()


def test_existing_annotation_with_no_new_aaaim_candidate():
    session, imported = imported_session()
    try:
        document = copy.deepcopy(imported)
        lactate = find_element(document, sid="S_IN", element_kind="species")
        original_engine = {
            "status": "no_candidate",
            "recommendations": [],
            "alternatives": [],
            "source_statuses": ["original only"],
            "unmatched": [{"source_status": "", "scope": "whole_entity"}],
        }
        lactate["engine_result"] = copy.deepcopy(original_engine)
        assert any("17234" in str(item.get("term") or item.get("resource_uri"))
                   for item in lactate["existing_annotations"])
        assert summary_category(document, lactate) == "identified"
        assert annotation_source(document, lactate) == "Existing model"
        assert (
            aaaim_details_message(document, lactate, imported=True)
            == "No new candidates found. Existing model annotation retained."
        )
        assert lactate["engine_result"] == original_engine
        assert session.source_bytes == IMPORT_MODEL.read_bytes()
    finally:
        session.shutdown_species()


def test_historical_original_only_row_keeps_existing_annotation():
    document = translated()
    lactate = find_element(document, sid="LAC", element_kind="species")
    assert lactate["engine_result"]["status"] == "unavailable"
    assert lactate["engine_result"]["source_statuses"] == ["original only"]
    assert summary_category(document, lactate) == "identified"
    assert annotation_source(document, lactate) == "Existing model"
    assert (
        aaaim_details_message(document, lactate, imported=False)
        == "No new candidates found. Existing model annotation retained."
    )


def test_existing_annotation_with_available_aaaim_recommendations():
    document = translated()
    glucose = find_element(document, sid="GLC", element_kind="species")
    assert glucose["existing_annotations"]
    assert glucose["engine_result"]["recommendations"]
    assert summary_category(document, glucose) == "identified"
    assert annotation_source(document, glucose) == "Existing model + AAAIM"
    assert aaaim_details_message(document, glucose, imported=False) is None


def test_aaaim_recommendations_without_existing_annotations():
    document = translated()
    gene = find_element(document, sid="TP53", element_kind="species")
    assert gene["existing_annotations"] == []
    assert summary_category(document, gene) == "suggested"
    assert annotation_source(document, gene) == "AAAIM"
    assert aaaim_details_message(document, gene, imported=False) is None


def test_no_existing_annotation_and_no_candidate():
    document = translated()
    unknown = find_element(document, sid="UNK", element_kind="species")
    assert unknown["engine_result"]["status"] == "no_candidate"
    assert summary_category(document, unknown) == "no_candidate"
    assert annotation_source(document, unknown) == "—"
    assert aaaim_details_message(document, unknown, imported=False) == "No new candidates found."


def test_component_bibliographic_and_model_annotations_are_not_whole_entity_identities():
    document = translated()
    gene = copy.deepcopy(find_element(document, sid="TP53", element_kind="species"))
    gene["engine_result"] = {"status": "no_candidate", "recommendations": [], "alternatives": []}
    cases = [
        {
            "term": "UNIPROT:P04637", "qualifier": "is", "qualifier_kind": "biological",
            "scope": "component", "component_id": "subunit_a",
        },
        {
            "term": "PUBMED:12345", "qualifier": "isDescribedBy", "qualifier_kind": "biological",
            "scope": "whole_entity",
        },
        {
            "term": "MODEL:fixture", "qualifier": "is", "qualifier_kind": "model",
            "scope": "whole_entity",
        },
    ]
    for annotation in cases:
        gene["existing_annotations"] = [annotation]
        assert summary_category(document, gene) == "no_candidate"
        assert annotation_source(document, gene) == "—"
        assert aaaim_details_message(document, gene, imported=False) == "No new candidates found."


def test_rejected_and_restored_recommendations_update_annotation_source():
    document = translated()
    gene = find_element(document, sid="TP53", element_kind="species")
    proposal_id = gene["engine_result"]["recommendations"][0]["proposal_id"]
    rejected = record_review_decision(
        document,
        {
            "decision_id": "reject-tp53-source",
            "proposal_id": proposal_id,
            "element": gene["identity"],
            "model_revision": document["model_revision"],
            "run_id": document["run_id"],
            "state": "rejected",
            "origin": "user_review",
        },
    )
    rejected_gene = find_element(rejected, sid="TP53", element_kind="species")
    assert annotation_source(rejected, rejected_gene) == "—"
    assert aaaim_details_message(rejected, rejected_gene, imported=False) == "No new candidates found."
    restored = record_review_decision(
        rejected,
        {
            "decision_id": "restore-tp53-source",
            "proposal_id": proposal_id,
            "element": gene["identity"],
            "model_revision": document["model_revision"],
            "run_id": document["run_id"],
            "state": "unreviewed",
            "origin": "user_review",
        },
    )
    restored_gene = find_element(restored, sid="TP53", element_kind="species")
    assert annotation_source(restored, restored_gene) == "AAAIM"
    assert aaaim_details_message(restored, restored_gene, imported=False) is None
    assert restored_gene["engine_result"] == gene["engine_result"]


def test_species_run_preserves_original_sbml_and_engine_results(species_workers, monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "test-only-noncredential")
    session, imported = imported_session()
    try:
        before = session.contract_payload()["session"]
        started = session.start_species(
            {"provider": "openai", "model": "gpt-test-success", "external_confirmed": True},
            session_id=before["id"],
            snapshot=str(before["snapshot"]),
        )
        session._species_thread.join(timeout=8)
        completed = session.contract_payload()
        glucose = find_element(completed, sid="S_IN", element_kind="species")
        product = find_element(completed, sid="S_OUT", element_kind="species")
        engine = copy.deepcopy(glucose["engine_result"])
        assert started["session"]["species_run"]["state"] in {"running", "completed"}
        assert completed["session"]["species_run"]["state"] == "completed"
        assert session.source_bytes == IMPORT_MODEL.read_bytes()
        assert annotation_source(completed, glucose) == "Existing model + AAAIM"
        assert annotation_source(completed, product) == "AAAIM"
        assert glucose["engine_result"] == engine
        assert find_element(imported, sid="S_IN", element_kind="species")["existing_annotations"] == glucose["existing_annotations"]
        assert species_workers
    finally:
        session.shutdown_species()
