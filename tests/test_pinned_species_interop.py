"""Offline interoperability checks against the real pinned AAAIM species workflow.

These tests skip unless AAAIM_CHECKOUT points at the authorized pin and the
current interpreter can import that checkout. Provider traffic is replaced by a
sitecustomize mock in the dedicated integration environment. The synthetic
AAAIM replacement module is not used.
"""

from __future__ import annotations

import os
import sys
import sysconfig
from pathlib import Path

import pytest

from companion.bridge import ReviewSession
from companion.contract import find_element
from companion.review_view import aaaim_details_message, annotation_source, summary_category
from companion.species_run import AAAIM_PIN, checkout_path

ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT / "fixtures" / "synthetic_phase4b_species_model.xml"
MOCK_RESPONSE = """S_GLC (chemical): "glucose"
S_COLON (chemical): "glucose"
S_UNK (chemical): "zzzxnotarealcompound999"
S_LAC (chemical): "zzzxnotarealcompound999"
S_CPLX (complex): "TP53" (gene); "glucose" (chemical)
Reason: synthetic offline mock
"""
SITECUSTOMIZE = f'''
import os
import socket
from types import SimpleNamespace

if os.environ.get("AAAIM_OFFLINE_MOCK"):
    def _blocked(*args, **kwargs):
        raise RuntimeError("network blocked during offline AAAIM interoperability test")

    socket.create_connection = _blocked

    class _Completions:
        def create(self, **kwargs):
            mode = os.environ.get("AAAIM_OFFLINE_MOCK")
            if mode == "fail":
                raise RuntimeError("mocked provider failure")
            content = {MOCK_RESPONSE!r} if mode == "success" else ""
            return SimpleNamespace(
                choices=[SimpleNamespace(message=SimpleNamespace(content=content))],
                usage=None,
                model=kwargs.get("model"),
            )

    class _OpenAI:
        def __init__(self, *args, **kwargs):
            self.chat = SimpleNamespace(completions=_Completions())

    import openai
    openai.OpenAI = _OpenAI
    import requests
    requests.post = _blocked
    requests.get = _blocked
'''


def _pin_available() -> bool:
    checkout = os.environ.get("AAAIM_CHECKOUT", "").strip()
    if not checkout:
        return False
    try:
        return checkout_path() == Path(checkout).resolve()
    except Exception:
        return False


pytestmark = pytest.mark.skipif(
    not _pin_available(),
    reason="Pinned AAAIM checkout is not configured for offline interoperability tests.",
)


@pytest.fixture
def offline_provider_mock(monkeypatch):
    site = Path(sysconfig.get_path("purelib"))
    hook = site / "sitecustomize.py"
    previous = hook.read_text(encoding="utf-8") if hook.is_file() else None
    hook.write_text(SITECUSTOMIZE, encoding="utf-8")
    monkeypatch.setenv("OPENAI_API_KEY", "test-only-noncredential")
    monkeypatch.setenv("HF_HUB_OFFLINE", "1")
    monkeypatch.setenv("TRANSFORMERS_OFFLINE", "1")
    monkeypatch.setenv("PYTHON_DOTENV_DISABLED", "1")
    try:
        yield
    finally:
        if previous is None:
            hook.unlink(missing_ok=True)
        else:
            hook.write_text(previous, encoding="utf-8")


def _opened_session():
    session = ReviewSession()
    before = session.contract_payload()["session"]
    imported = session.open_model(
        MODEL.read_bytes(), session_id=before["id"], snapshot=str(before["snapshot"]),
    )
    return session, imported


def _run(session, mock_mode, monkeypatch):
    monkeypatch.setenv("AAAIM_OFFLINE_MOCK", mock_mode)
    before = session.contract_payload()["session"]
    started = session.start_species(
        {"provider": "openai", "model": "gpt-4o-mini", "external_confirmed": True},
        session_id=before["id"], snapshot=str(before["snapshot"]),
    )
    session._species_thread.join(timeout=90)
    assert session._species_thread is not None
    assert not session._species_thread.is_alive()
    return started["session"]["species_run"], session.contract_payload()


def test_pinned_checkout_imports_public_species_entry_point():
    checkout = checkout_path()
    assert checkout.name
    sys.path.insert(0, str(checkout))
    from core import annotate_model
    from core.feedback import AnnotationResult

    assert callable(annotate_model)
    assert AnnotationResult.__name__ == "AnnotationResult"
    assert Path(annotate_model.__code__.co_filename).resolve().is_relative_to(checkout)
    assert AAAIM_PIN == "fdbd0ab5d23809bb59b7e0cb4b0e77323a4eec2f"


def test_pinned_worker_translates_real_species_outcomes(offline_provider_mock, monkeypatch):
    session, imported = _opened_session()
    original = MODEL.read_bytes()
    try:
        run, completed = _run(session, "success", monkeypatch)
        assert completed["session"]["species_run"]["state"] == "completed"
        assert completed["run_id"] == run["id"]
        assert session.source_bytes == original
        assert completed["provenance"]["source_pin_aaaim"] == AAAIM_PIN

        glucose = find_element(completed, sid="S_GLC", element_kind="species")
        assert glucose["existing_annotations"]
        assert glucose["engine_result"]["status"] == "recommendation_available"
        assert any(
            annotation["term"] == "CHEBI:17234"
            for group in glucose["engine_result"]["recommendations"] + glucose["engine_result"]["alternatives"]
            for annotation in group["annotations"]
        )
        assert summary_category(completed, glucose) == "identified"

        unmatched = find_element(completed, sid="S_UNK", element_kind="species")
        assert unmatched["engine_result"]["status"] == "no_candidate"
        assert unmatched["engine_result"]["recommendations"] == []
        assert summary_category(completed, unmatched) == "no_candidate"

        colon = find_element(completed, sid="S_COLON", element_kind="species")
        assert colon["existing_annotations"]
        assert colon["engine_result"]["status"] == "recommendation_available"
        assert colon["engine_result"].get("source_statuses") == ["predicted only"]
        assert summary_category(completed, colon) == "identified"

        existing_only = find_element(completed, sid="S_LAC", element_kind="species")
        assert any(item.get("term") == "CHEBI:24996" or "24996" in str(item.get("resource_uri"))
                   for item in existing_only["existing_annotations"])
        assert existing_only["engine_result"]["recommendations"] == []
        assert "original only" in (existing_only["engine_result"].get("source_statuses") or [])
        assert existing_only["engine_result"]["status"] == "no_candidate"
        assert summary_category(completed, existing_only) == "identified"
        assert annotation_source(completed, existing_only) == "Existing model"
        assert (
            aaaim_details_message(completed, existing_only, imported=True)
            == "No new candidates found. Existing model annotation retained."
        )
        assert annotation_source(completed, glucose) == "Existing model + AAAIM"
        assert annotation_source(completed, unmatched) == "—"

        complex_element = find_element(completed, sid="S_CPLX", element_kind="species")
        scopes = {
            group["scope"]
            for group in complex_element["engine_result"]["recommendations"]
            + complex_element["engine_result"]["alternatives"]
        }
        assert scopes == {"component"}
        component_types = {
            group.get("component_type")
            for group in complex_element["engine_result"]["recommendations"]
        }
        assert "gene" in component_types
        assert "chemical" in component_types
        assert summary_category(completed, complex_element) == "suggested"
        assert annotation_source(completed, complex_element) == "AAAIM"

        reaction = find_element(completed, sid="R_KEEP", element_kind="reaction")
        assert "engine_result" not in reaction
        imported_glucose = find_element(imported, sid="S_GLC", element_kind="species")
        assert glucose["identity"] == imported_glucose["identity"]
    finally:
        session.shutdown_species()


def test_pinned_provider_failure_does_not_install_species_results(offline_provider_mock, monkeypatch):
    session, imported = _opened_session()
    try:
        run, failed = _run(session, "fail", monkeypatch)
        species_run = failed["session"]["species_run"]
        assert species_run["id"] == run["id"]
        assert species_run["state"] == "failed"
        assert any("complete species result" in event["message"] for event in species_run["events"])
        assert "run_id" not in failed
        unmatched = find_element(failed, sid="S_UNK", element_kind="species")
        assert unmatched == find_element(imported, sid="S_UNK", element_kind="species")
        assert session.source_bytes == MODEL.read_bytes()
    finally:
        session.shutdown_species()
