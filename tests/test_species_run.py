"""Species process lifecycle, validation and authoritative result installation."""

import json
from pathlib import Path

import pytest

from companion import species_run
from companion.bridge import ReviewSession, SessionConflict
from companion.contract import ContractError, find_element
from companion.species_run import validate_configuration

MODEL = Path(__file__).resolve().parents[1] / "fixtures" / "synthetic_phase4a_model.xml"


def opened_session():
    session = ReviewSession()
    before = session.contract_payload()["session"]
    imported = session.open_model(MODEL.read_bytes(), session_id=before["id"], snapshot=str(before["snapshot"]))
    return session, imported


def start(session, *, model="gpt-test-success", replace_review=False, **configuration):
    base = session.contract_payload()["session"]
    return session.start_species(
        {"provider": "openai", "model": model, "external_confirmed": True, "replace_review": replace_review,
         **configuration},
        session_id=base["id"], snapshot=str(base["snapshot"]),
    )["session"]["species_run"]


def result(session):
    session._species_thread.join(timeout=8)
    assert not session._species_thread.is_alive()
    return session.contract_payload()


@pytest.mark.parametrize(("changes", "env", "message"), [
    ({"provider": "ollama"}, True, "Select OpenAI, OpenRouter or Local model"),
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
        "provider": "openrouter", "model": "openrouter/free", "method": "direct",
    }


def test_species_worker_translates_results_without_mutating_original_model(species_workers):
    session, imported = opened_session()
    try:
        run = start(session)
        completed = result(session)
        assert completed["run_id"] == run["id"]
        assert completed["session"]["species_run"]["state"] == "completed"
        assert completed["configuration"]["method"] == "direct"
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


@pytest.mark.parametrize("method", ["bm25", "", None, []])
def test_unknown_species_retrieval_methods_are_rejected(method):
    with pytest.raises(ContractError, match="Choose Direct or RAG"):
        validate_configuration({"provider": "openai", "method": method})


def test_rag_resource_gate_and_propagation(monkeypatch, tmp_path, species_workers):
    monkeypatch.setenv("AAAIM_CHECKOUT", str(tmp_path))
    session, imported = opened_session()
    try:
        assert "existing Chroma store" in imported["session"]["rag_prerequisite"]
        with pytest.raises(ContractError, match="existing Chroma store"):
            start(session, model="gpt-test-rag", method="rag")
        assert not species_workers
        assert not (tmp_path / "data").exists()
        assert "species_run" not in session.contract_payload()["session"]
        monkeypatch.setattr(species_run, "rag_prerequisite", lambda checkout: None)
        run = start(session, model="gpt-test-rag", method="rag")
        completed = result(session)
        assert completed["run_id"] == run["id"]
        assert run["configuration"]["method"] == completed["configuration"]["method"] == "rag"
        assert "Retrieval method: RAG" in run["events"][0]["message"]
        assert completed["session"]["species_run"]["stage"] == "preparing_results"
    finally:
        session.shutdown_species()


@pytest.mark.parametrize("field", [
    "model", "external_confirmed", "device", "quantization", "max_new_tokens",
    "max_total_tokens", "prefill_chunk_size",
])
def test_local_configuration_rejects_hosted_fields_and_runtime_overrides(local_model_directory, field):
    path = local_model_directory()
    with pytest.raises(ContractError, match="accept only a model directory"):
        validate_configuration({"provider": "local", "model_dir": str(path), field: "override"})


def start_local(session, path, *, replace_review=False):
    base = session.contract_payload()["session"]
    return session.start_species(
        {"provider": "local", "model_dir": str(path), "replace_review": replace_review},
        session_id=base["id"], snapshot=str(base["snapshot"]),
    )


def test_verified_pin_enables_native_local_provider(species_workers):
    session, imported = opened_session()
    assert imported["session"]["native_local_available"] is True
    assert not species_workers
    assert session.contract_payload() == imported


def test_local_configuration_accepts_absolute_directory_with_spaces_without_keys(monkeypatch, local_model_directory):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    path = local_model_directory()
    assert validate_configuration({"provider": "local", "model_dir": str(path)}) == {
        "provider": "local", "model_dir": str(path.resolve()), "method": "direct",
    }
    for bad in ("relative directory", str(path / "missing"), str(path / "config.json")):
        with pytest.raises(ContractError, match="path|directory"):
            validate_configuration({"provider": "local", "model_dir": bad})
    with pytest.raises(ContractError, match="Hosted providers require a model name"):
        validate_configuration({"provider": "openai", "model": "gpt-test", "model_dir": str(path)})
    with pytest.raises(ContractError, match="requires Direct with Local model"):
        validate_configuration({"provider": "local", "model_dir": str(path), "method": "rag"})


def test_local_worker_constructs_native_interface_and_retains_prior_results_on_failure_and_cancel(
    monkeypatch, local_species_workers, local_model_directory,
):
    session, imported = opened_session()
    assert imported["session"]["native_local_available"] is True
    success = local_model_directory()
    failure = local_model_directory("fail")
    waiting = local_model_directory("wait")
    # The child asserts that both dummy keys and the configured hosted URL are stripped.
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-only-noncredential")
    monkeypatch.setenv("OPENAI_BASE_URL", "https://example.invalid")
    try:
        running = start_local(session, success)
        complete = result(session)
        run_id = complete["run_id"]
        assert complete["session"]["species_run"]["state"] == "completed"
        assert running["session"]["species_run"]["configuration"] == {"provider": "local", "method": "direct"}
        assert complete["configuration"]["provider"] == "local"
        assert "model_dir" not in complete["configuration"]
        assert success.name not in json.dumps(complete)
        assert session.source_bytes == MODEL.read_bytes()

        species = find_element(complete, sid="S_OUT", element_kind="species")
        review = {
            "element": species["identity"], "model_revision": complete["model_revision"], "run_id": run_id,
            "proposal_id": species["engine_result"]["recommendations"][0]["proposal_id"],
            "decision_id": "local-review", "state": "accepted", "origin": "user_review",
        }
        session.apply_review(review, session_id=imported["session"]["id"])
        with pytest.raises(ContractError, match="Confirm replacing"):
            start_local(session, failure)
        monkeypatch.delenv("OPENAI_API_KEY")
        monkeypatch.delenv("OPENROUTER_API_KEY")
        start_local(session, failure, replace_review=True)
        failed = result(session)
        assert failed["session"]["species_run"]["state"] == "failed"
        assert "CUDA/NF4" in failed["session"]["species_run"]["events"][-1]["message"]
        assert failure.name not in json.dumps(failed)
        assert "PROVIDER_SENSITIVE_SENTINEL" not in json.dumps(failed)
        assert failed["run_id"] == run_id and failed["review_decisions"][0]["decision_id"] == "local-review"

        started = start_local(session, waiting, replace_review=True)["session"]["species_run"]
        cancelling = session.cancel_species(started["id"], session_id=started["session_id"])
        assert cancelling["session"]["species_run"]["events"][-1]["message"] == (
            "Cancellation requested for local species annotation."
        )
        cancelled = result(session)
        assert cancelled["session"]["species_run"]["state"] == "cancelled"
        assert cancelled["run_id"] == run_id and cancelled["review_decisions"] == failed["review_decisions"]
        assert len(local_species_workers) == 3
    finally:
        session.shutdown_species()
