"""Isolated process entry point for the pinned AAAIM species workflow."""

import json
import logging
import sys
from pathlib import Path


class AcquisitionFailures(logging.Handler):
    """Observe primary acquisition failures that AAAIM may recover from per chunk."""

    failed = False

    def emit(self, record):
        if record.getMessage().startswith((
            "No response from LLM for chunk", "LLM query failed for chunk", "Failed to format prompt for chunk",
        )):
            self.failed = True


def run(checkout: str, model: str, provider: str, method: str) -> str:
    sys.path.insert(0, checkout)
    local = provider == "local"
    try:
        from core import annotate_model
        if local:
            from core.local_llm import LocalLLM
    except (ImportError, OSError):
        return "local_dependency" if local else "dependency"

    llm_model = model
    if local:
        try:
            llm_model = LocalLLM(
                model, device="cuda:0", quantization="nf4",
                max_new_tokens=1024, max_total_tokens=8192, prefill_chunk_size=512,
            )
        except Exception:
            return "local_runtime"

    failures = AcquisitionFailures(level=logging.ERROR)
    logging.getLogger("core.annotation_workflow").addHandler(failures)
    Path("started").touch()
    try:
        result = annotate_model(
            model_file=str(Path("model.xml").resolve()), annotate="species",
            llm_model=llm_model, method=method, entity_type="auto",
            database=["chebi", "ncbigene", "uniprot"],
            save_to=str(Path("output").resolve()), verbose=False,
        )
    except FileNotFoundError:
        return "resources"
    except Exception:
        return "local_runtime" if local else "execution"

    # The historical API also returns (empty DataFrame, error metrics) on failure.
    if isinstance(result, tuple):
        if local:
            return "local_runtime"
        error_metrics = result[1]
        problem = error_metrics.get("error", "") if isinstance(error_metrics, dict) else ""
        if isinstance(problem, str) and problem.startswith(("No response", "LLM query failed", "Failed to parse")):
            return "provider"
        return "execution"
    table = getattr(result, "species_recommendations_df", None)
    metrics = getattr(result, "metrics", {})
    if table is None or (isinstance(metrics, dict) and metrics.get("error")) or failures.failed:
        return "local_runtime" if local else "provider"
    try:
        table.to_csv("species.csv", index=False)
    except (OSError, ValueError):
        return "output"
    return "completed"


if __name__ == "__main__":
    Path("outcome.json").write_text(json.dumps(run(*sys.argv[1:])), encoding="utf-8")
