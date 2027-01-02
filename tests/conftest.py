"""Deterministic test-only AAAIM module run through the real isolated worker."""

from pathlib import Path

import pytest

from companion import bridge, species_run


@pytest.fixture
def species_workers(monkeypatch, tmp_path):
    checkout = tmp_path / "fake_upstream"
    core = checkout / "core"
    core.mkdir(parents=True)
    (core / "local_llm.py").write_text(
        '''
import os
from pathlib import Path


class LocalLLM:
    def __init__(self, model_path, *, device, quantization, max_new_tokens,
                 max_total_tokens, prefill_chunk_size):
        self.path = Path(model_path)
        assert self.path.is_absolute()
        assert " " in self.path.name and (self.path / "config.json").is_file()
        assert (device, quantization, max_new_tokens, max_total_tokens, prefill_chunk_size) == (
            "cuda:0", "nf4", 1024, 8192, 512,
        )
        for name in ("OPENAI_API_KEY", "OPENROUTER_API_KEY", "OPENAI_BASE_URL"):
            assert name not in os.environ
        for name in ("HF_HUB_OFFLINE", "TRANSFORMERS_OFFLINE", "PYTHON_DOTENV_DISABLED"):
            assert os.environ.get(name) == "1"
        self.scenario = self.path.name.split()[-1]
''',
        encoding="utf-8",
    )
    (core / "__init__.py").write_text(
        '''
import csv
from pathlib import Path
from time import monotonic, sleep
from types import SimpleNamespace
from .local_llm import LocalLLM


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
    assert (annotate, entity_type) == ("species", "auto")
    assert method == ("rag" if llm_model == "gpt-test-rag" else "direct")
    assert database == ["chebi", "ncbigene", "uniprot"]
    assert Path(model_file).parent == Path.cwd() == Path(save_to).parent
    local = isinstance(llm_model, LocalLLM)
    if not local:
        assert isinstance(llm_model, str)
    if llm_model == "gpt-test-fail" or (local and llm_model.scenario == "fail"):
        print("PROVIDER_SENSITIVE_SENTINEL", flush=True)
        return None, {"error": f"LLM query failed: {llm_model.path if local else ''} PROVIDER_SENSITIVE_SENTINEL"}
    if llm_model == "gpt-test-wait" or (local and llm_model.scenario == "wait"):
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


@pytest.fixture
def local_model_directory(tmp_path):
    def make(scenario="success"):
        directory = tmp_path / f"Mock Qwen checkpoint {scenario}"
        directory.mkdir(exist_ok=True)
        (directory / "config.json").write_text("{}", encoding="utf-8")
        return directory

    return make


@pytest.fixture
def local_species_workers(monkeypatch, species_workers):
    # Permit only the test double to exercise the future native interface.
    monkeypatch.setattr(species_run, "LOCAL_INTERFACE_PIN", species_run.AAAIM_PIN)
    return species_workers
