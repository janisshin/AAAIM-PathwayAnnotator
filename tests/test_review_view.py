"""Presentation-rule tests for overview counts and the five-candidate display."""

from __future__ import annotations

import copy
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
from companion.contract import find_element, record_review_decision  # noqa: E402
from companion.review_view import (  # noqa: E402
    DISPLAY_LIMIT,
    display_candidates,
    filter_keeps,
    identifiers_org_url,
    summary_category,
    summary_counts,
)

FIXTURES = ROOT / "fixtures"


def translated():
    snapshot = read_json(FIXTURES / "synthetic_phase2_model_snapshot.json")
    return translate_saved_outputs(
        model_snapshot=snapshot,
        run_id="synthetic-phase2-run",
        species_rows=read_csv_rows(FIXTURES / "synthetic_phase2_species.csv"),
        reaction_rows=read_csv_rows(FIXTURES / "synthetic_phase2_reactions.csv"),
        reaction_evidence=read_jsonl(FIXTURES / "synthetic_phase2_reaction_evidence.jsonl"),
    )


def test_reaction_recommendation_label_comes_from_matching_evidence():
    document = translated()
    reaction = find_element(document, sid="R_HEX", element_kind="reaction")
    recommendation = reaction["engine_result"]["recommendations"][0]
    assert recommendation["label"] == "synthetic hexokinase candidate"
    assert recommendation["annotations"][0]["label"] == "synthetic hexokinase candidate"
    alternative = reaction["engine_result"]["alternatives"][0]
    assert alternative["label"] == "synthetic alternative reaction"


def test_identifiers_org_urls_use_supported_namespaces_only():
    assert identifiers_org_url(term="CHEBI:17234") == "https://identifiers.org/CHEBI:17234"
    assert identifiers_org_url(term="UNIPROT:P04637") == "https://identifiers.org/uniprot:P04637"
    assert identifiers_org_url(term="NCBI:7157") == "https://identifiers.org/ncbigene:7157"
    assert identifiers_org_url(term="KEGG:R00299") == "https://identifiers.org/kegg.reaction:R00299"
    assert (
        identifiers_org_url(resource_uri="https://identifiers.org/CHEBI:24996")
        == "https://identifiers.org/CHEBI:24996"
    )
    assert identifiers_org_url(term="UNKNOWN:1") is None


def test_existing_annotations_count_as_identified_and_review_does_not_apply_them():
    document = translated()
    glucose = find_element(document, sid="GLC", element_kind="species")
    lactate = find_element(document, sid="LAC", element_kind="species")
    gene = find_element(document, sid="TP53", element_kind="species")
    assert summary_category(document, glucose) == "identified"
    assert summary_category(document, lactate) == "identified"
    assert summary_category(document, gene) == "suggested"
    accepted = record_review_decision(
        document,
        {
            "decision_id": "accept-tp53",
            "proposal_id": gene["engine_result"]["recommendations"][0]["proposal_id"],
            "element": gene["identity"],
            "model_revision": document["model_revision"],
            "run_id": document["run_id"],
            "state": "accepted",
            "origin": "user_review",
        },
    )
    assert summary_category(accepted, find_element(accepted, sid="TP53", element_kind="species")) == "suggested"
    assert find_element(accepted, sid="TP53", element_kind="species")["existing_annotations"] == []


def test_overview_counts_and_filters_follow_aaaim_states():
    document = translated()
    molecules = summary_counts(document, "species")
    reactions = summary_counts(document, "reaction")
    assert molecules["identified"] == 2  # GLC, LAC
    assert molecules["suggested"] == 3  # TP53, P53, CPLX
    assert molecules["abstained"] == 1  # AMBIG
    assert molecules["no_candidate"] == 1  # UNK
    assert reactions["suggested"] == 1
    assert reactions["abstained"] == 1
    assert reactions["excluded"] == 1
    assert reactions["error"] == 1
    ambig = find_element(document, sid="AMBIG", element_kind="species")
    unknown = find_element(document, sid="UNK", element_kind="species")
    assert summary_category(document, ambig) == "abstained"
    assert filter_keeps(document, ambig, "review")
    assert not filter_keeps(document, ambig, "nothing")
    assert filter_keeps(document, unknown, "nothing")
    assert filter_keeps(document, find_element(document, sid="TP53", element_kind="species"), "review")
    failed = find_element(document, sid="R_FAIL", element_kind="reaction")
    assert failed["engine_result"]["status"] == "technical_failure"
    assert summary_category(document, failed) == "error"


@pytest.mark.parametrize(("fields", "identified"), [
    ({"qualifier": "is"}, True),
    ({"qualifier": "is", "qualifier_kind": "biological"}, True),
    ({"qualifier": "isDescribedBy", "term": "PUBMED:12345"}, False),
    ({"qualifier": "isVersionOf"}, False),
    ({"qualifier": "hasPart"}, False),
    ({"qualifier": "is", "qualifier_kind": "model"}, False),
    ({"qualifier": "is", "scope": "component", "component_id": "subunit_a"}, False),
    ({"qualifier": "is", "component_id": "subunit_a"}, False),
    ({"qualifier": ""}, False),
])
def test_identified_requires_an_exact_whole_entity_biological_assertion(fields, identified):
    document = translated()
    gene = find_element(document, sid="TP53", element_kind="species")
    annotation = {"term": "NCBI:7157", "scope": "whole_entity", **fields}
    gene["existing_annotations"] = [annotation]
    assert summary_category(document, gene) == ("identified" if identified else "suggested")
    assert filter_keeps(document, gene, "identified") is identified
    assert gene["existing_annotations"] == [annotation]


def test_rejecting_every_visible_candidate_updates_suggested_counts():
    document = translated()
    gene = find_element(document, sid="TP53", element_kind="species")
    rejected = record_review_decision(
        document,
        {
            "decision_id": "reject-tp53",
            "proposal_id": gene["engine_result"]["recommendations"][0]["proposal_id"],
            "element": gene["identity"],
            "model_revision": document["model_revision"],
            "run_id": document["run_id"],
            "state": "rejected",
            "origin": "user_review",
        },
    )
    assert summary_category(rejected, find_element(rejected, sid="TP53", element_kind="species")) == "no_candidate"
    restored = record_review_decision(
        rejected,
        {
            "decision_id": "restore-tp53",
            "proposal_id": gene["engine_result"]["recommendations"][0]["proposal_id"],
            "element": gene["identity"],
            "model_revision": document["model_revision"],
            "run_id": document["run_id"],
            "state": "unreviewed",
            "origin": "user_review",
        },
    )
    assert summary_category(restored, find_element(restored, sid="TP53", element_kind="species")) == "suggested"


def test_display_limit_keeps_primary_recommendation_outside_first_five_alternatives():
    document = translated()
    element = copy.deepcopy(find_element(document, sid="GLC", element_kind="species"))
    recommendation = element["engine_result"]["recommendations"][0]
    element["engine_result"]["alternatives"] = [
        {
            "proposal_id": f"GLC:alt:{index}",
            "identity": f"CHEBI:ALT{index}",
            "annotations": [{"term": f"CHEBI:ALT{index}", "label": f"alt {index}"}],
        }
        for index in range(1, 7)
    ]
    displayed = display_candidates(document, element)
    ids = [item["group"]["proposal_id"] for item in displayed]
    assert recommendation["proposal_id"] in ids
    assert ids[0] == recommendation["proposal_id"]
    assert len(displayed) == DISPLAY_LIMIT
    assert element["engine_result"]["alternatives"][5]["proposal_id"] == "GLC:alt:6"
    assert len(element["engine_result"]["alternatives"]) == 6


def test_abstention_shows_ranked_alternatives_without_endorsement():
    document = translated()
    element = copy.deepcopy(find_element(document, sid="AMBIG", element_kind="species"))
    element["engine_result"]["recommendations"] = []
    element["engine_result"]["alternatives"] = [
        {
            "proposal_id": f"AMBIG:alt:{index}",
            "annotations": [{"term": f"CHEBI:A{index}"}],
        }
        for index in range(1, 7)
    ]
    displayed = display_candidates(document, element)
    assert len(displayed) == DISPLAY_LIMIT
    assert all(item["endorsed"] is False for item in displayed)
    assert [item["group"]["proposal_id"] for item in displayed] == [
        f"AMBIG:alt:{index}" for index in range(1, 6)
    ]
    assert len(element["engine_result"]["alternatives"]) == 6
