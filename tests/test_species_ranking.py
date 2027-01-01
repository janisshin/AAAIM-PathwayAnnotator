"""Live species ranking provenance: retrieval order is not LLM endorsement."""

from companion.adapter import translate_saved_outputs
from companion.contract import find_element


SNAPSHOT = {
    "model_id": "ranking-fixture",
    "model_revision": "sha256:ranking-fixture",
    "species": [{"sid": "glucose", "name": "glucose"}],
}


def _row(**fields):
    row = {
        "id": "glucose",
        "type": "chemical",
        "annotation": "CHEBI:4167",
        "annotation_label": "D-glucopyranose",
        "identity": "CHEBI:4167",
        "identity_rank": 1,
        "retrieval_identity_rank": 1,
        "candidate_rank": 1,
        "status": "predicted only",
        "update_annotation": "add",
        "qualifier": "is",
    }
    row.update(fields)
    return row


def test_live_matching_retrieval_ranks_are_not_treated_as_llm_recommendations():
    translated = translate_saved_outputs(
        model_snapshot=SNAPSHOT,
        run_id="live-retrieval",
        species_rows=[
            _row(),
            _row(
                annotation="CHEBI:42758", annotation_label="aldehydo-D-glucose",
                identity="CHEBI:42758", identity_rank=2, retrieval_identity_rank=2,
                candidate_rank=2, update_annotation="ignore",
            ),
            _row(
                annotation="CHEBI:17234", annotation_label="glucose",
                identity="CHEBI:17234", identity_rank=3, retrieval_identity_rank=3,
                candidate_rank=3, update_annotation="ignore",
            ),
        ],
        provenance={"source": "live_species"},
    )
    glucose = find_element(translated, sid="glucose", element_kind="species")
    engine = glucose["engine_result"]
    assert engine["recommendations"] == []
    assert [group["identity"] for group in engine["alternatives"]] == [
        "CHEBI:4167", "CHEBI:42758", "CHEBI:17234",
    ]
    assert engine["ranking_provenance"] == "retrieval"
    assert engine["alternatives"][0]["annotations"][0]["source_update_annotation"] == "add"
    assert engine["status"] == "recommendation_available"


def test_live_reordered_ranks_keep_post_ranking_identity_as_recommendation():
    translated = translate_saved_outputs(
        model_snapshot=SNAPSHOT,
        run_id="live-reordered",
        species_rows=[
            _row(
                annotation="CHEBI:17234", annotation_label="glucose",
                identity="CHEBI:17234", identity_rank=1, retrieval_identity_rank=3,
            ),
            _row(
                annotation="CHEBI:4167", identity="CHEBI:4167",
                identity_rank=2, retrieval_identity_rank=1, update_annotation="ignore",
            ),
        ],
        provenance={"source": "live_species"},
    )
    glucose = find_element(translated, sid="glucose", element_kind="species")
    engine = glucose["engine_result"]
    assert engine["ranking_provenance"] == "reordered"
    assert engine["recommendations"][0]["identity"] == "CHEBI:17234"
    assert engine["alternatives"][0]["identity"] == "CHEBI:4167"


def test_saved_output_rank_one_mapping_is_unchanged():
    translated = translate_saved_outputs(
        model_snapshot=SNAPSHOT,
        run_id="saved-output",
        species_rows=[_row()],
    )
    glucose = find_element(translated, sid="glucose", element_kind="species")
    assert glucose["engine_result"]["recommendations"][0]["identity"] == "CHEBI:4167"
    assert "ranking_provenance" not in glucose["engine_result"]
