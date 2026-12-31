"""Species process lifecycle, validation and authoritative result installation."""

import json
from pathlib import Path

import pytest

from companion.bridge import ReviewSession, SessionConflict
from companion.contract import ContractError, find_element
from companion.species_run import validate_configuration

MODEL = Path(__file__).resolve().parents[1] / "fixtures" / "synthetic_phase4a_model.xml"


def opened_session():
    session = ReviewSession()
    before = session.contract_payload()["session"]
    imported = session.open_model(MODEL.read_bytes(), session_id=before["id"], snapshot=str(before["snapshot"]))
    return session, imported


def start(session, *, model="gpt-test-success", replace_review=False):
    base = session.contract_payload()["session"]
    return session.start_species(
        {"provider": "openai", "model": model, "external_confirmed": True, "replace_review": replace_review},
        session_id=base["id"], snapshot=str(base["snapshot"]),
    )["session"]["species_run"]


def result(session):
    session._species_thread.join(timeout=8)
    assert not session._species_thread.is_alive()
    return session.contract_payload()


@pytest.mark.parametrize(("changes", "env", "message"), [
    ({"provider": "local"}, True, "Select OpenAI or OpenRouter"),
    ({"model": "meta-llama/test"}, True, "gpt-"),
    ({"external_confirmed": False}, True, "Confirm sending"),
    ({}, False, "OPENAI_API_KEY"),
])
def test_provider_configuration_rejects_unsupported_or_unconfirmed_requests(monkeypatch, changes, env, message):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    if env:
        monkeypatch.setenv("OPENAI_API_KEY", "test-only-noncredential")
    request = {"provider": "openai", "model": "gpt-test", "external_confirmed": True, **changes}
    with pytest.raises(ContractError, match=message):
        validate_configuration(request)
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-only-noncredential")
    assert validate_configuration({"provider": "openrouter", "model": "openrouter/free",
                                   "external_confirmed": True}) == {
        "provider": "openrouter", "model": "openrouter/free",
    }


def test_species_worker_translates_results_without_mutating_original_model(species_workers):
    session, imported = opened_session()
    try:
        run = start(session)
        completed = result(session)
        assert completed["run_id"] == run["id"]
        assert completed["session"]["species_run"]["state"] == "completed"
        assert completed["contract_version"] == "1.2"
        assert session.source_bytes == MODEL.read_bytes()
        original = find_element(imported, sid="S_IN", element_kind="species")
        species = find_element(completed, sid="S_IN", element_kind="species")
        assert species["identity"] == original["identity"]
        assert species["existing_annotations"] == original["existing_annotations"]
        assert species["engine_result"]["recommendations"][0]["annotations"][0]["term"] == "CHEBI:17234"
        assert species["engine_result"]["alternatives"][0]["annotations"][0]["term"] == "CHEBI:24996"
        grouped = find_element(completed, sid="S_OUT", element_kind="species")["engine_result"]["recommendations"][0]
        assert grouped["annotations"][0]["scope"] == "component"
        assert grouped["annotations"][0]["component_type"] == "gene"
        assert find_element(completed, sid="S_MOD", element_kind="species")["engine_result"]["status"] == "abstention"
        assert "engine_result" not in find_element(completed, sid="R_IMPORT", element_kind="reaction")
        assert not species_workers[0].directory.exists()

        decision = {
            "element": species["identity"], "model_revision": completed["model_revision"], "run_id": run["id"],
            "proposal_id": species["engine_result"]["recommendations"][0]["proposal_id"],
            "decision_id": "review-live", "state": "accepted", "origin": "user_review",
        }
        session.apply_review(decision, session_id=run["session_id"])
        with pytest.raises(ContractError, match="Confirm replacing"):
            start(session)
        retry = start(session, model="gpt-test-fail", replace_review=True)
        failed = result(session)
        assert failed["session"]["species_run"]["state"] == "failed"
        assert failed["session"]["species_run"]["id"] == retry["id"]
        assert failed["run_id"] == run["id"]
        assert failed["review_decisions"][0]["decision_id"] == "review-live"
        assert "PROVIDER_SENSITIVE_SENTINEL" not in json.dumps(failed)

        replacing = start(session, replace_review=True)
        replaced = result(session)
        assert replaced["run_id"] == replacing["id"]
        assert replaced["review_decisions"] == []
        with pytest.raises(ContractError):
            session.apply_review(decision, session_id=run["session_id"])
    finally:
        session.shutdown_species()


def test_cancel_blocks_overlap_and_late_work_cannot_replace_a_retry(species_workers):
    session, imported = opened_session()
    try:
        run = start(session, model="gpt-test-wait")
        with pytest.raises(ContractError, match="active run"):
            start(session)
        latest = session.contract_payload()["session"]
        with pytest.raises(ContractError, match="active run"):
            session.open_model(MODEL.read_bytes(), session_id=latest["id"], snapshot=str(latest["snapshot"]))
        cancelled = session.cancel_species(run["id"], session_id=run["session_id"])
        assert cancelled["session"]["species_run"]["state"] == "cancelling"
        terminal = result(session)
        assert terminal["session"]["species_run"]["state"] == "cancelled"
        assert terminal["elements"] == imported["elements"] and "run_id" not in terminal

        retry = start(session, model="gpt-test-wait")
        with pytest.raises(SessionConflict):
            session.cancel_species(run["id"], session_id=run["session_id"])
        assert retry["id"] != run["id"]
        assert session.contract_payload()["session"]["species_run"]["state"] == "running"
        (species_workers[-1].directory / "release").touch()
        assert result(session)["run_id"] == retry["id"]
    finally:
        session.shutdown_species()
