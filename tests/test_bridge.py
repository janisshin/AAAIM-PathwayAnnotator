"""Focused tests for the loopback saved-output review bridge."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from companion.bridge import ReviewSession  # noqa: E402
from companion.contract import CONTRACT_VERSION, find_element  # noqa: E402


def test_bridge_loads_synthetic_contract_output():
    session = ReviewSession()
    payload = session.contract_payload()
    assert payload["contract_version"] == CONTRACT_VERSION
    assert payload["prototype"]["synthetic_saved_results"] is True
    glucose = find_element(payload, sid="GLC", element_kind="species")
    assert glucose["engine_result"]["status"] == "recommendation_available"
    complex_element = find_element(payload, sid="CPLX", element_kind="species")
    assert {group["component_id"] for group in complex_element["engine_result"]["recommendations"]} == {
        "cplx_A",
        "cplx_B",
    }


def test_bridge_review_preserves_engine_results_and_existing_annotations():
    session = ReviewSession()
    original = session.contract_payload()
    glucose = find_element(original, sid="GLC", element_kind="species")
    decision = {
        "decision_id": "bridge-accept-glc",
        "proposal_id": glucose["engine_result"]["recommendations"][0]["proposal_id"],
        "element": glucose["identity"],
        "model_revision": original["model_revision"],
        "run_id": original["run_id"],
        "state": "accepted",
        "origin": "user_review",
    }
    updated = session.apply_review(decision, session_id=original["session"]["id"])
    updated_glucose = find_element(updated, sid="GLC", element_kind="species")
    assert updated_glucose["engine_result"] == glucose["engine_result"]
    assert updated_glucose["existing_annotations"] == glucose["existing_annotations"]
    recorded = updated["review_decisions"][-1]
    assert recorded["state"] == "accepted"
    assert recorded["revision_status"] == "current"
    terms = {item["term"] for item in recorded["proposed_change"]["annotations"]}
    assert terms == {"CHEBI:17234", "CHEBI:4167"}
    restored = json.loads(json.dumps(updated))
    assert restored["review_decisions"][-1]["proposal_id"] == decision["proposal_id"]
