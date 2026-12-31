"""Loopback review and local SBML model-session bridge.

Serves the translated interchange document and review operations on
127.0.0.1 only. There are no live annotation endpoints, provider
credentials, or unrestricted filesystem access.
"""

from __future__ import annotations

import json
import sys
from copy import deepcopy
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Lock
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

FIXTURES = ROOT / "fixtures"
FRONTEND_DIST = ROOT / "frontend" / "dist"
HOST = "127.0.0.1"
DEFAULT_PORT = 8765
MAX_BODY = 64 * 1024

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
        return payload

    def _require_session(self, session_id: str, snapshot: str | None = None) -> None:
        if session_id != self.session_id:
            raise SessionConflict(invalidated=True)
        if snapshot is not None and snapshot != str(self.snapshot):
            raise SessionConflict(invalidated=False)

    def open_model(self, source: bytes, *, session_id: str, snapshot: str) -> dict[str, Any]:
        with self._review_lock:
            self._require_session(session_id, snapshot)
        imported = project_sbml(source)
        with self._review_lock:
            self._require_session(session_id, snapshot)
            self.document = imported
            self.source_bytes = source
            self.session_id = uuid4().hex
            self.snapshot += 1
            return self._snapshot_payload()

    def apply_review(self, decision: dict[str, Any], *, session_id: str) -> dict[str, Any]:
        with self._review_lock:
            self._require_session(session_id)
            if self.source_bytes is not None:
                raise ContractError("Imported models are read-only in this checkpoint.")
            updated = record_review_decision(self.document, decision)
            if updated["elements"] != self.document["elements"]:
                raise ContractError("Review decisions must preserve model elements and engine results.")
            self.document = updated
            self.snapshot += 1
            return self._snapshot_payload()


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
        if parsed.path.startswith("/api/"):
            self._send_json(404, {"error": "unknown endpoint"})
            return
        self._serve_static(parsed.path)

    def do_POST(self) -> None:  # noqa: N802
        if not self._valid_host() or self.headers.get("Origin") != f'http://{self.headers.get("Host")}':
            self._send_json(403, {"error": "Requests must originate from this local bridge."})
            return
        parsed = urlparse(self.path)
        if parsed.path not in ("/api/review", "/api/model"):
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
                    raise ContractError("review decision must be an object")
                payload = SESSION.apply_review(decision, session_id=session_id)
        except SessionConflict as exc:
            code = "session_invalidated" if exc.invalidated else "snapshot_conflict"
            self._send_json(409, {"error": str(exc), "code": code})
            return
        except ModelImportError as exc:
            self._send_json(400, {"error": str(exc), "import_reason": str(exc)})
            return
        except ValueError as exc:
            self._send_json(400, {"error": str(exc)})
            return
        self._send_json(200, payload)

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
    print("Loopback only. Starts with synthetic saved results. No live annotation.", flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.", flush=True)
    finally:
        httpd.server_close()


if __name__ == "__main__":
    main()
