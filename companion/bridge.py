"""Loopback saved-output review bridge for the Phase 3 prototype.

Serves the translated interchange document and review operations on
127.0.0.1 only. There are no live annotation endpoints, provider
credentials, or unrestricted filesystem access.
"""

from __future__ import annotations

import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Lock
from typing import Any
from urllib.parse import urlparse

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


class ReviewSession:
    def __init__(self) -> None:
        self._review_lock = Lock()
        self.document = load_saved_document()
        self.original_engine = {
            (
                element["identity"]["element_kind"],
                element["identity"]["sid"],
            ): json.loads(json.dumps(element.get("engine_result")))
            for element in self.document["elements"]
        }
        self.original_existing = {
            (
                element["identity"]["element_kind"],
                element["identity"]["sid"],
            ): json.loads(json.dumps(element.get("existing_annotations")))
            for element in self.document["elements"]
        }

    def contract_payload(self) -> dict[str, Any]:
        payload = json.loads(dumps(self.document))
        payload["prototype"] = {
            "synthetic_saved_results": True,
            "notice": (
                "This prototype displays synthetic saved AAAIM interchange "
                "results. It does not run annotation inference."
            ),
            "contract_version": CONTRACT_VERSION,
        }
        return payload

    def apply_review(self, decision: dict[str, Any]) -> dict[str, Any]:
        # Publish each validated ledger append and capture its response together.
        with self._review_lock:
            updated = record_review_decision(self.document, decision)
            self._assert_originals_unchanged(updated)
            self.document = updated
            return self.contract_payload()

    def _assert_originals_unchanged(self, document: dict[str, Any]) -> None:
        for element in document["elements"]:
            key = (element["identity"]["element_kind"], element["identity"]["sid"])
            if element.get("engine_result") != self.original_engine[key]:
                raise ContractError("review decisions must not mutate engine recommendations")
            if element.get("existing_annotations") != self.original_existing[key]:
                raise ContractError("review decisions must not mutate existing annotations")


SESSION = ReviewSession()


class BridgeHandler(BaseHTTPRequestHandler):
    server_version = "AAAIMReviewBridge/0.3"

    def log_message(self, format: str, *args: Any) -> None:
        sys.stderr.write("%s - %s\n" % (self.address_string(), format % args))

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        if parsed.path == "/api/health":
            self._send_json(
                200,
                {
                    "ok": True,
                    "loopback_only": True,
                    "contract_version": CONTRACT_VERSION,
                    "synthetic_saved_results": True,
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
        parsed = urlparse(self.path)
        if parsed.path != "/api/review":
            self._send_json(404, {"error": "unknown endpoint"})
            return
        length = int(self.headers.get("Content-Length") or "0")
        if length <= 0 or length > MAX_BODY:
            self._send_json(400, {"error": "invalid request body"})
            return
        raw = self.rfile.read(length)
        try:
            decision = json.loads(raw.decode("utf-8"))
            if not isinstance(decision, dict):
                raise ContractError("review decision must be an object")
            payload = SESSION.apply_review(decision)
        except (ContractError, json.JSONDecodeError, ValueError) as exc:
            self._send_json(400, {"error": str(exc)})
            return
        self._send_json(200, payload)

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
    print("Loopback only. Synthetic saved results. No live annotation.", flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.", flush=True)
    finally:
        httpd.server_close()


if __name__ == "__main__":
    main()
