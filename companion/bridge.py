"""Loopback review and local SBML model-session bridge.

Serves local model sessions, review and species jobs on 127.0.0.1 only.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from copy import deepcopy
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from subprocess import TimeoutExpired
from threading import Lock, Thread
from time import monotonic
from typing import Any
from urllib.parse import urlparse
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from companion.adapter import (  # noqa: E402
    read_csv_rows,
    read_json,
    read_jsonl,
    translate_saved_outputs,
)
from companion.contract import (  # noqa: E402
    CONTRACT_VERSION,
    ContractError,
    dumps,
    record_review_decision,
)
from companion.model_import import MAX_MODEL_BYTES, ModelImportError, project_sbml  # noqa: E402
from companion import species_run  # noqa: E402
from companion.species_run import (  # noqa: E402
    ACTIVE, FAILURES, LOCAL_RAG_UNAVAILABLE, METHODS, SpeciesRun, Worker,
    credential_status, launch_worker, local_provider_available,
    translate_results, validate_configuration,
)

FIXTURES = ROOT / "fixtures"
FRONTEND_DIST = ROOT / "frontend" / "dist"
HOST = "127.0.0.1"
DEFAULT_PORT = 8765
MAX_BODY = 64 * 1024
DIRECTORY_PICKER_LOCK = Lock()

STATIC_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".wasm": "application/wasm",
    ".json": "application/json; charset=utf-8",
    ".svg": "image/svg+xml",
    ".ico": "image/x-icon",
    ".txt": "text/plain; charset=utf-8",
    ".map": "application/json; charset=utf-8",
}


def choose_model_directory(initial: str) -> str | None:
    if sys.platform != "win32":
        raise ContractError("Browse is available on Windows. Enter the local model directory manually.")
    if not DIRECTORY_PICKER_LOCK.acquire(blocking=False):
        raise ContractError("Finish or cancel the open directory picker first.")
    try:
        # The browser's file input cannot return an absolute directory path.
        script = """
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
Add-Type -AssemblyName System.Windows.Forms
$dialog = New-Object System.Windows.Forms.FolderBrowserDialog
$dialog.Description = 'Select the local model directory'
$dialog.ShowNewFolderButton = $false
$dialog.SelectedPath = $env:AAAIM_PICKER_INITIAL
$owner = New-Object System.Windows.Forms.Form
$owner.TopMost = $true
try {
    if ($dialog.ShowDialog($owner) -eq [System.Windows.Forms.DialogResult]::OK) {
        [Console]::Write($dialog.SelectedPath)
    }
} finally {
    $dialog.Dispose()
    $owner.Dispose()
}
"""
        shell = Path(os.environ["SystemRoot"]) / "System32/WindowsPowerShell/v1.0/powershell.exe"
        result = subprocess.run(
            [str(shell), "-NoProfile", "-NonInteractive", "-STA", "-Command", script],
            env={**os.environ, "AAAIM_PICKER_INITIAL": initial},
            capture_output=True, check=True, encoding="utf-8",
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        return result.stdout or None
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        raise ContractError("Could not open the Windows directory picker. Enter the directory manually.") from exc
    finally:
        DIRECTORY_PICKER_LOCK.release()


def load_saved_document() -> dict[str, Any]:
    snapshot = read_json(FIXTURES / "synthetic_phase2_model_snapshot.json")
    return translate_saved_outputs(
        model_snapshot=snapshot,
        run_id="synthetic-phase2-run",
        species_rows=read_csv_rows(FIXTURES / "synthetic_phase2_species.csv"),
        reaction_rows=read_csv_rows(FIXTURES / "synthetic_phase2_reactions.csv"),
        reaction_evidence=read_jsonl(FIXTURES / "synthetic_phase2_reaction_evidence.jsonl"),
        configuration={"annotate": "both", "synthetic": True},
        provenance={
            "fixture": "synthetic_phase2",
            "prototype": "phase3_saved_output_review",
            "synthetic_saved_results": True,
        },
    )


class SessionConflict(ValueError):
    """Request targets a superseded bridge, session or import base."""

    def __init__(self, *, invalidated: bool) -> None:
        super().__init__("The model session changed. Reload this page and retry.")
        self.invalidated = invalidated


class ReviewSession:
    def __init__(self) -> None:
        self._review_lock = Lock()
        self.bridge_id = uuid4().hex
        self.session_id = uuid4().hex
        self.snapshot = 0
        self.source_bytes: bytes | None = None
        self.document = load_saved_document()
        self.species_run: SpeciesRun | None = None
        self._species_thread: Thread | None = None

    def contract_payload(self) -> dict[str, Any]:
        with self._review_lock:
            return self._snapshot_payload()

    def _snapshot_payload(self) -> dict[str, Any]:
        saved = self.source_bytes is None
        payload = json.loads(dumps(self.document)) if saved else deepcopy(self.document)
        payload["session"] = {
            "bridge_id": self.bridge_id,
            "id": self.session_id,
            "snapshot": self.snapshot,
            "mode": "saved_output" if saved else "imported",
            "source_sha256": None if saved else self.document["model_revision"],
        }
        if saved:
            payload["prototype"] = {
                "synthetic_saved_results": True,
                "contract_version": CONTRACT_VERSION,
            }
        else:
            payload["session"]["credentials"] = credential_status()
            payload["session"]["native_local_available"] = local_provider_available()
            checkout = os.getenv("AAAIM_CHECKOUT")
            payload["session"]["rag_prerequisite"] = species_run.rag_prerequisite(Path(checkout) if checkout else None)
            payload["session"]["local_rag_prerequisite"] = LOCAL_RAG_UNAVAILABLE
        if self.species_run is not None:
            payload["session"]["species_run"] = self.species_run.payload()
        return payload

    def _require_session(self, session_id: str, snapshot: str | None = None) -> None:
        if session_id != self.session_id:
            raise SessionConflict(invalidated=True)
        if snapshot is not None and snapshot != str(self.snapshot):
            raise SessionConflict(invalidated=False)

    def open_model(self, source: bytes, *, session_id: str, snapshot: str) -> dict[str, Any]:
        with self._review_lock:
            self._require_session(session_id, snapshot)
            self._require_idle()
        imported = project_sbml(source)
        with self._review_lock:
            self._require_session(session_id, snapshot)
            self._require_idle()
            self.document = imported
            self.source_bytes = source
            self.species_run = None
            self.session_id = uuid4().hex
            self.snapshot += 1
            return self._snapshot_payload()

    def apply_review(self, decision: dict[str, Any], *, session_id: str) -> dict[str, Any]:
        with self._review_lock:
            self._require_session(session_id)
            self._require_idle()
            if self.source_bytes is not None and "run_id" not in self.document:
                raise ContractError("Imported models are read-only in this checkpoint.")
            updated = record_review_decision(self.document, decision)
            if updated["elements"] != self.document["elements"]:
                raise ContractError("Review decisions must preserve model elements and engine results.")
            self.document = updated
            self.snapshot += 1
            return self._snapshot_payload()

    def _require_idle(self) -> None:
        if self.species_run is not None and self.species_run.state in ACTIVE:
            raise ContractError("Wait for species annotation to finish or cancel the active run.")

    def species_status(self, session_id: str, snapshot: str) -> dict[str, Any]:
        with self._review_lock:
            self._require_session(session_id)
            return {"unchanged": True} if snapshot == str(self.snapshot) else self._snapshot_payload()

    def browse_model_directory(self, initial: str, *, session_id: str) -> str | None:
        with self._review_lock:
            self._require_session(session_id)
            self._require_idle()
            if self.source_bytes is None:
                raise ContractError("Open an SBML model before choosing a local model directory.")
        directory = choose_model_directory(initial)
        with self._review_lock:
            self._require_session(session_id)
        return directory

    def start_species(self, request: dict, *, session_id: str, snapshot: str) -> dict:
        with self._review_lock:
            self._require_session(session_id, snapshot)
            self._require_idle()
            if self.source_bytes is None or not any(
                item["identity"]["element_kind"] == "species" for item in self.document["elements"]
            ):
                raise ContractError("Open an SBML model with species before starting annotation.")
            if self.document["review_decisions"] and request.get("replace_review") is not True:
                raise ContractError("Confirm replacing the previous species results and review decisions.")
            configuration = validate_configuration(request)
            worker = launch_worker(self.source_bytes, configuration)
            public_configuration = {key: configuration[key] for key in ("provider", "model", "method") if key in configuration}
            run = SpeciesRun(self.session_id, self.document["model_revision"], public_configuration)
            method = METHODS[configuration["method"]]
            run.event("INFO", f"Species annotation worker started. Retrieval method: {method}.")
            thread = Thread(target=self._observe_species, args=(run, worker, self.document), daemon=True)
            try:
                thread.start()
            except RuntimeError as exc:
                worker.stop()
                worker.scratch.cleanup()
                raise ContractError("Could not monitor the isolated species worker.") from exc
            self.species_run = run
            self.snapshot += 1
            self._species_thread = thread
            return self._snapshot_payload()

    def cancel_species(self, run_id: str, *, session_id: str) -> dict:
        with self._review_lock:
            self._require_session(session_id)
            run = self.species_run
            if run is None or run.run_id != run_id:
                raise SessionConflict(invalidated=False)
            if run.state == "running":
                run.state = "cancelling"
                if run.configuration["provider"] == "local":
                    run.event("WARNING", "Cancellation requested for local species annotation.")
                else:
                    run.event("WARNING", "Cancellation requested. Provider requests or costs already incurred may remain.")
                run.cancel.set()
                self.snapshot += 1
            return self._snapshot_payload()

    def _observe_species(self, run: SpeciesRun, worker: Worker, source_document: dict) -> None:
        failure = "local_runtime" if run.configuration["provider"] == "local" else "execution"
        translated = None
        reported_started = False
        try:
            while True:
                exited = worker.process.poll() is not None
                if not reported_started and (worker.directory / "started").is_file():
                    with self._review_lock:
                        if self.species_run is run:
                            run.stage = "workflow"
                            run.event("INFO", "AAAIM species workflow started.")
                            self.snapshot += 1
                    reported_started = True
                if run.cancel.is_set() or exited:
                    break
                try:
                    worker.process.wait(timeout=0.2)
                except TimeoutExpired:
                    pass
            if run.cancel.is_set():
                worker.stop()
            elif worker.process.returncode == 0:
                failure = "output"
                outcome = read_json(worker.directory / "outcome.json")
                if outcome == "completed":
                    with self._review_lock:
                        if self.species_run is run and run.state == "running":
                            run.stage = "preparing_results"
                            self.snapshot += 1
                    csv_path = worker.directory / "species.csv"
                    if csv_path.stat().st_size > 32 * 1024 * 1024:
                        raise ValueError("Output exceeds the local result limit.")
                    rows = read_csv_rows(csv_path)
                    if any(not row.get("id") or "annotation" not in row for row in rows):
                        raise ValueError("Invalid species result columns.")
                    translated = translate_results(source_document, run, rows)
                elif isinstance(outcome, str) and outcome in FAILURES:
                    failure = outcome
        except (OSError, ValueError):
            pass
        finally:
            worker.stop()
            try:
                worker.scratch.cleanup()
            except OSError:
                cleanup_failed = True
            else:
                cleanup_failed = False
        with self._review_lock:
            if self.species_run is not run or self.session_id != run.session_id or (
                self.document["model_revision"] != run.fingerprint
            ):
                return
            run.duration = monotonic() - run.started
            if cleanup_failed:
                run.event("WARNING", "Could not clean up all temporary worker files.")
            if run.state == "cancelling":
                run.state = "cancelled"
                run.event("WARNING", "Species annotation cancelled. Previous review state was retained.")
            elif translated is None:
                run.state = "failed"
                run.event("ERROR", FAILURES[failure])
            else:
                self.document = translated
                run.state = "completed"
                run.event("SUCCESS", "Species annotation completed. Results are available for review.")
            self.snapshot += 1

    def shutdown_species(self) -> None:
        with self._review_lock:
            run = self.species_run
            thread = self._species_thread
            if run is not None and run.state in ACTIVE:
                run.state = "cancelling"
                run.cancel.set()
        if thread is not None:
            thread.join()


SESSION = ReviewSession()


class BridgeHandler(BaseHTTPRequestHandler):
    server_version = "AAAIMReviewBridge/0.3"
    timeout = 15

    def log_message(self, format: str, *args: Any) -> None:
        sys.stderr.write("%s - %s\n" % (self.address_string(), format % args))

    def do_GET(self) -> None:  # noqa: N802
        if not self._valid_host():
            self._send_json(403, {"error": "Use the loopback address printed by the bridge."})
            return
        parsed = urlparse(self.path)
        if parsed.path == "/api/health":
            self._send_json(
                200,
                {
                    "ok": True,
                    "loopback_only": True,
                    "contract_version": CONTRACT_VERSION,
                    "synthetic_saved_results": SESSION.source_bytes is None,
                },
            )
            return
        if parsed.path == "/api/contract":
            self._send_json(200, SESSION.contract_payload())
            return
        if parsed.path == "/api/species":
            try:
                payload = SESSION.species_status(
                    self.headers.get("X-Model-Session", ""), self.headers.get("X-Model-Snapshot", ""),
                )
            except SessionConflict as exc:
                self._send_conflict(exc)
                return
            self._send_json(200, payload)
            return
        if parsed.path.startswith("/api/"):
            self._send_json(404, {"error": "unknown endpoint"})
            return
        self._serve_static(parsed.path)

    def do_POST(self) -> None:  # noqa: N802
        if not self._valid_host() or self.headers.get("Origin") != f'http://{self.headers.get("Host")}':
            self._send_json(403, {"error": "Requests must originate from this local bridge."})
            return
        parsed = urlparse(self.path)
        if parsed.path not in ("/api/review", "/api/model", "/api/model-directory", "/api/species", "/api/species/cancel"):
            self._send_json(404, {"error": "unknown endpoint"})
            return
        importing = parsed.path == "/api/model"
        expected_type = "application/octet-stream" if importing else "application/json"
        if self.headers.get_content_type() != expected_type:
            self._send_json(415, {"error": f"Expected {expected_type}."})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            length = 0
        limit = MAX_MODEL_BYTES if importing else MAX_BODY
        if length > limit:
            self._send_json(413, {"error": "SBML uploads must be no larger than 4 MiB." if importing else "Review request too large."})
            return
        if length <= 0 or self.headers.get("Transfer-Encoding"):
            self._send_json(400, {"error": "invalid request body"})
            return
        raw = self.rfile.read(length)
        if len(raw) != length:
            self._send_json(400, {"error": "Incomplete request body."})
            return
        session_id = self.headers.get("X-Model-Session", "")
        try:
            if importing:
                payload = SESSION.open_model(
                    raw, session_id=session_id, snapshot=self.headers.get("X-Model-Snapshot", ""),
                )
            else:
                decision = json.loads(raw.decode("utf-8"))
                if not isinstance(decision, dict):
                    raise ContractError("The request must contain a JSON object.")
                if parsed.path == "/api/model-directory":
                    initial = decision.get("initial")
                    if not isinstance(initial, str):
                        raise ContractError("Expected the current local model directory.")
                    payload = {"directory": SESSION.browse_model_directory(initial, session_id=session_id)}
                elif parsed.path == "/api/species":
                    payload = SESSION.start_species(
                        decision, session_id=session_id, snapshot=self.headers.get("X-Model-Snapshot", ""),
                    )
                elif parsed.path == "/api/species/cancel":
                    payload = SESSION.cancel_species(decision.get("run_id", ""), session_id=session_id)
                else:
                    payload = SESSION.apply_review(decision, session_id=session_id)
        except SessionConflict as exc:
            self._send_conflict(exc)
            return
        except ModelImportError as exc:
            self._send_json(400, {"error": str(exc), "import_reason": str(exc)})
            return
        except ContractError as exc:
            details = (
                {"species_reason": str(exc)} if parsed.path.startswith("/api/species")
                else {"import_reason": str(exc)} if importing or parsed.path == "/api/model-directory" else {}
            )
            self._send_json(400, {"error": str(exc), **details})
            return
        except ValueError as exc:
            self._send_json(400, {"error": str(exc)})
            return
        self._send_json(200, payload)

    def _send_conflict(self, exc: SessionConflict) -> None:
        code = "session_invalidated" if exc.invalidated else "snapshot_conflict"
        self._send_json(409, {"error": str(exc), "code": code})

    def _valid_host(self) -> bool:
        port = self.server.server_address[1]
        expected = HOST if port == 80 else f"{HOST}:{port}"
        return self.headers.get("Host") == expected

    def _serve_static(self, path: str) -> None:
        relative = "index.html" if path in ("", "/") else path.lstrip("/")
        if ".." in Path(relative).parts:
            self._send_json(403, {"error": "forbidden"})
            return
        target = (FRONTEND_DIST / relative).resolve()
        dist_root = FRONTEND_DIST.resolve()
        if dist_root not in target.parents and target != dist_root:
            self._send_json(403, {"error": "forbidden"})
            return
        if not target.is_file():
            self._send_json(404, {"error": "not found"})
            return
        data = target.read_bytes()
        content_type = STATIC_TYPES.get(target.suffix.lower(), "application/octet-stream")
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def _send_json(self, status: int, payload: dict[str, Any]) -> None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)


def main(argv: list[str] | None = None) -> None:
    args = list(sys.argv[1:] if argv is None else argv)
    port = DEFAULT_PORT
    if args:
        port = int(args[0])
    if not FRONTEND_DIST.is_dir():
        raise SystemExit(
            f"frontend build output is missing: {FRONTEND_DIST}. "
            "Build the frontend before launching the bridge."
        )
    httpd = ThreadingHTTPServer((HOST, port), BridgeHandler)
    print(f"Saved-output review prototype: http://{HOST}:{port}/", flush=True)
    print("Loopback only. Starts with synthetic saved results. Species annotation requires explicit confirmation.", flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.", flush=True)
    finally:
        SESSION.shutdown_species()
        httpd.server_close()


if __name__ == "__main__":
    main()
