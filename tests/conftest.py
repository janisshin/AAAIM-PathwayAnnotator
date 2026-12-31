"""Deterministic test-only AAAIM module run through the real isolated worker."""

from pathlib import Path

import pytest

from companion import bridge, species_run


@pytest.fixture
def species_workers(monkeypatch, tmp_path):
    checkout = tmp_path / "fake_upstream"
    core = checkout / "core"
    core.mkdir(parents=True)
    (core / "__init__.py").write_text(
        '''
import csv
from pathlib import Path
from time import monotonic, sleep
from types import SimpleNamespace


class SpeciesTable:
    def to_csv(self, path, index=False):
        assert index is False
        with open(path, "w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(["id", "type", "annotation", "identity", "identity_rank",
                             "qualifier", "status", "identity_status", "component_id",
                             "component_type", "component_name"])
            writer.writerows([
                ["S_IN", "chemical", "CHEBI:17234", "CHEBI:17234", 1, "is", "original and predicted", "supported", "", "", ""],
                ["S_IN", "chemical", "CHEBI:24996", "CHEBI:24996", 2, "is", "predicted only", "supported", "", "", ""],
                ["S_OUT", "complex", "NCBIGENE:7157", "NCBIGENE:7157", 1, "hasPart", "predicted only", "supported", "part_a", "gene", "Synthetic gene component"],
                ["S_MOD", "protein", "", "", "", "", "", "unresolved", "", "", ""],
            ])


def annotate_model(model_file, annotate, llm_model, method, entity_type, database, save_to, verbose):
    assert (annotate, method, entity_type) == ("species", "direct", "auto")
    assert database == ["chebi", "ncbigene", "uniprot"]
    assert Path(model_file).parent == Path.cwd() == Path(save_to).parent
    if llm_model == "gpt-test-fail":
        print("PROVIDER_SENSITIVE_SENTINEL", flush=True)
        return None, {"error": "LLM query failed: PROVIDER_SENSITIVE_SENTINEL"}
    if llm_model == "gpt-test-wait":
        deadline = monotonic() + 20
        while not Path("release").exists() and monotonic() < deadline:
            sleep(0.03)
        if not Path("release").exists():
            raise RuntimeError("Test worker timed out")
    Path(model_file).write_bytes(b"WORKER_CHANGED_ITS_COPY")
    return SimpleNamespace(species_recommendations_df=SpeciesTable(), metrics={})
''',
        encoding="utf-8",
    )
    monkeypatch.setattr(species_run, "checkout_path", lambda: checkout)
    monkeypatch.setenv("OPENAI_API_KEY", "test-only-noncredential")
    workers = []

    def launch(source, configuration):
        worker = species_run.launch_worker(source, configuration)
        workers.append(worker)
        return worker

    monkeypatch.setattr(bridge, "launch_worker", launch)
    yield workers
    for worker in workers:
        worker.stop()
