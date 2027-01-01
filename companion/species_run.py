"""Configuration, process isolation and translation for a species run."""

from __future__ import annotations

import os
import re
import subprocess
import sys
from copy import deepcopy
from dataclasses import dataclass, field
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event
from time import monotonic, time
from uuid import uuid4

from .adapter import translate_saved_outputs
from .contract import ContractError, dumps

AAAIM_PIN = "fdbd0ab5d23809bb59b7e0cb4b0e77323a4eec2f"
LOCAL_INTERFACE_PIN = "3bc213370930a79f75b237bdc9f68c3dc92fb558"
LOCAL_UNAVAILABLE = "Native local inference is unavailable with the production AAAIM revision."
PROVIDERS = {"openai": "OPENAI_API_KEY", "openrouter": "OPENROUTER_API_KEY"}
ACTIVE = {"running", "cancelling"}
FAILURES = {
    "dependency": "AAAIM or its Python dependencies could not be imported. Check the bridge environment.",
    "resources": "AAAIM reference resources are missing. Check the pinned checkout's data directory.",
    "provider": "AAAIM did not return a complete species result. Check provider credentials, model access and connectivity.",
    "execution": "AAAIM stopped during species annotation. Check the pinned dependency and provider configuration.",
    "local_dependency": "AAAIM native local inference could not be imported. Check the approved AAAIM revision and Python environment.",
    "local_runtime": "Local species annotation failed. Check the model files and AAAIM's CUDA/NF4 runtime requirements.",
    "output": "AAAIM species output could not be loaded. The previous results were retained.",
}


def credential_status() -> dict[str, bool]:
    return {provider: bool(os.getenv(key, "").strip()) for provider, key in PROVIDERS.items()}


def local_provider_available() -> bool:
    return AAAIM_PIN == LOCAL_INTERFACE_PIN


def validate_configuration(request: dict) -> dict[str, str]:
    provider, model = request.get("provider"), request.get("model")
    if provider == "local":
        if request.keys() - {"provider", "model_dir", "replace_review"}:
            raise ContractError("Local requests accept only a model directory and review-replacement confirmation.")
        value = request.get("model_dir")
        if not isinstance(value, str) or not value.strip():
            raise ContractError("Enter the absolute path to the local model directory.")
        try:
            directory = Path(value)
            if directory.drive.startswith(("\\\\", "//")) or not directory.is_absolute():
                raise ContractError("Enter an absolute local filesystem path to the model directory.")
            directory = directory.resolve(strict=True)
            if directory.drive.startswith(("\\\\", "//")):
                raise ContractError("Choose a local model directory, such as one on a local drive.")
            if not directory.is_dir() or not (directory / "config.json").is_file():
                raise ContractError("Choose an existing model directory containing config.json.")
        except (OSError, RuntimeError, ValueError) as exc:
            if isinstance(exc, ContractError):
                raise
            raise ContractError("The local model directory could not be opened. Check the path and read access.") from exc
        return {"provider": "local", "model_dir": str(directory)}

    if not isinstance(provider, str) or provider not in PROVIDERS:
        raise ContractError("Select OpenAI, OpenRouter or Local model.")
    if "model_dir" in request:
        raise ContractError("Hosted providers require a model name. Model directories are for Local model.")
    if not isinstance(model, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9./:_-]{0,127}", model):
        raise ContractError("Enter a supported provider model name.")
    prefixes = ("gpt-",) if provider == "openai" else ("openrouter/", "meta-llama/")
    if not any(model.startswith(prefix) and len(model) > len(prefix) for prefix in prefixes):
        raise ContractError(f"Use a {provider} model name beginning with {' or '.join(prefixes)}.")
    if request.get("external_confirmed") is not True:
        raise ContractError("Confirm sending model-derived information to the external provider.")
    if not credential_status()[provider]:
        raise ContractError(f"Set {PROVIDERS[provider]} in the bridge environment and restart it.")
    return {"provider": provider, "model": model}


def checkout_path() -> Path:
    configured = os.getenv("AAAIM_CHECKOUT")
    if not configured:
        raise ContractError("Set AAAIM_CHECKOUT to the verified local AAAIM checkout before starting the bridge.")
    checkout = Path(configured).resolve()
    try:
        head = subprocess.run(
            ["git", "-C", str(checkout), "rev-parse", "HEAD"],
            capture_output=True, text=True, check=True, timeout=5,
        ).stdout.strip()
        source_diff = subprocess.run(
            ["git", "-C", str(checkout), "diff", "--quiet", "HEAD", "--", "core", "utils"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=5,
        ).returncode
    except (OSError, subprocess.SubprocessError) as exc:
        raise ContractError("AAAIM_CHECKOUT could not be verified with local Git.") from exc
    if head != AAAIM_PIN or source_diff or not (checkout / "core" / "annotation_workflow.py").is_file():
        raise ContractError(f"Use an unchanged AAAIM source checkout at {AAAIM_PIN}.")
    return checkout


@dataclass
class Worker:
    process: subprocess.Popen
    scratch: TemporaryDirectory

    @property
    def directory(self) -> Path:
        return Path(self.scratch.name)

    def stop(self) -> None:
        if self.process.poll() is None:
            try:
                self.process.terminate()
            except ProcessLookupError:
                self.process.wait()
                return
            try:
                self.process.wait(timeout=2)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait()


def launch_worker(source: bytes, configuration: dict[str, str]) -> Worker:
    provider = configuration["provider"]
    local = provider == "local"
    if local and not local_provider_available():
        raise ContractError(LOCAL_UNAVAILABLE)
    checkout = checkout_path()
    scratch = TemporaryDirectory(prefix="aaaim-species-")
    work = Path(scratch.name)
    try:
        (work / "model.xml").write_bytes(source)
        env = os.environ.copy()
        for name in PROVIDERS.values():
            if name != PROVIDERS.get(provider):
                env.pop(name, None)
        if local:
            env.pop("OPENAI_BASE_URL", None)
            env["HF_HUB_DISABLE_TELEMETRY"] = "1"
            model_args = [configuration["model_dir"], "local"]
        else:
            # Use the endpoint named in the confirmation, even if the host overrides it.
            env["OPENAI_BASE_URL"] = "https://api.openai.com/v1"
            model_args = [configuration["model"]]
        env["PYTHON_DOTENV_DISABLED"] = "1"
        env["HF_HUB_OFFLINE"] = "1"
        env["TRANSFORMERS_OFFLINE"] = "1"
        process = subprocess.Popen(
            [sys.executable, "-I", "-B", str(Path(__file__).with_name("species_worker.py")),
             str(checkout), *model_args],
            cwd=work, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
    except OSError as exc:
        scratch.cleanup()
        raise ContractError("Could not create the isolated AAAIM worker. Check Python and temporary directory access.") from exc
    return Worker(process, scratch)


@dataclass
class SpeciesRun:
    session_id: str
    fingerprint: str
    configuration: dict[str, str]
    run_id: str = field(default_factory=lambda: uuid4().hex)
    started: float = field(default_factory=monotonic)
    started_at_ms: int = field(default_factory=lambda: int(time() * 1000))
    duration: float | None = None
    state: str = "running"
    events: list[dict[str, str]] = field(default_factory=list)
    cancel: Event = field(default_factory=Event)

    def event(self, severity: str, message: str) -> None:
        self.events.append({"severity": severity, "message": message})

    def payload(self) -> dict:
        return {
            "id": self.run_id, "session_id": self.session_id, "fingerprint": self.fingerprint,
            "configuration": dict(self.configuration), "state": self.state,
            "started_at_ms": self.started_at_ms, "duration_seconds": self.duration,
            "events": deepcopy(self.events),
        }


def translate_results(document: dict, run: SpeciesRun, rows: list[dict]) -> dict:
    species = [
        {"sid": item["identity"]["sid"], "name": item.get("display_name")}
        for item in document["elements"] if item["identity"]["element_kind"] == "species"
    ]
    translated = translate_saved_outputs(
        model_snapshot={"model_id": document["model_id"], "model_revision": document["model_revision"],
                        "species": species},
        run_id=run.run_id, species_rows=rows,
        configuration={**run.configuration, "annotate": "species", "method": "direct",
                       "entity_type": "auto", "database": ["chebi", "ncbigene", "uniprot"]},
        provenance={"source_pin_aaaim": AAAIM_PIN, "source": "live_species"},
    )
    source = {item["identity"]["sid"]: item for item in translated["elements"]}
    updated = deepcopy(document)
    for item in updated["elements"]:
        if item["identity"]["element_kind"] == "species":
            result = source[item["identity"]["sid"]]
            for field in ("entity_classification", "engine_result"):
                item.pop(field, None)
                if field in result:
                    item[field] = result[field]
    for field in ("contract_version", "run_id", "review_decisions", "configuration", "provenance"):
        updated[field] = translated[field]
    dumps(updated)
    return updated
