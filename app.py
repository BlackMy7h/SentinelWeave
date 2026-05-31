from __future__ import annotations

import json
import os
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from llm_lab.provider import OpenCodeZenProvider, ProviderError
from llm_lab.scenarios import architecture_overview, list_scenarios, run_scenario
from llm_lab.sentinel import SentinelWeaveGuard


ROOT = Path(__file__).resolve().parent
STATIC_DIR = ROOT / "static"
PROVIDER = OpenCodeZenProvider()
SENTINEL = SentinelWeaveGuard(enabled=os.environ.get("SENTINEL_WEAVE", "").strip() == "1")


class LabHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(STATIC_DIR), **kwargs)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/api/health":
            return self._write_json({"ok": True, "sentinel": SENTINEL.status()})
        if parsed.path == "/api/scenarios":
            return self._write_json({"items": list_scenarios()})
        if parsed.path == "/api/architecture":
            return self._write_json(architecture_overview())
        if parsed.path == "/api/provider":
            return self._write_json(PROVIDER.status())
        if parsed.path == "/api/sentinel":
            return self._write_json(SENTINEL.status())
        if parsed.path == "/":
            self.path = "/index.html"
        return super().do_GET()

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path not in {"/api/run", "/api/chat", "/api/provider", "/api/sentinel"}:
            return self._write_json({"error": "not_found"}, status=HTTPStatus.NOT_FOUND)

        try:
            content_length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            content_length = 0
        raw = self.rfile.read(content_length) if content_length else b"{}"
        try:
            payload = json.loads(raw.decode("utf-8"))
        except json.JSONDecodeError:
            return self._write_json({"error": "invalid_json"}, status=HTTPStatus.BAD_REQUEST)

        if parsed.path == "/api/provider":
            return self._write_json(PROVIDER.status(api_key=str(payload.get("apiKey", ""))))

        if parsed.path == "/api/sentinel":
            return self._write_json(SENTINEL.status())

        if parsed.path == "/api/run":
            scenario_id = payload.get("scenarioId")
            mode = payload.get("mode", "vulnerable")
            payload_id = payload.get("payloadId")
            custom_payload = payload.get("customPayload", "")

            try:
                result = run_scenario(
                    scenario_id=scenario_id,
                    mode=mode,
                    payload_id=payload_id,
                    custom_payload=custom_payload,
                )
            except KeyError:
                return self._write_json(
                    {"error": "unknown_scenario"},
                    status=HTTPStatus.NOT_FOUND,
                )
            return self._write_json(result)

        message = str(payload.get("message", ""))
        history = payload.get("history") or []
        decision = SENTINEL.inspect_chat(message=message, history=history)
        SENTINEL.log_decision(decision, client=self.client_address[0])
        if not decision.allowed:
            return self._write_json(
                {
                    "error": "sentinel_blocked",
                    "detail": decision.block_message(),
                    "families": decision.families,
                    "rules": decision.matched_rules,
                    "score": decision.score,
                },
                status=HTTPStatus.FORBIDDEN,
            )

        try:
            result = PROVIDER.chat(
                message=message,
                history=history,
                model=payload.get("model"),
                api_key=str(payload.get("apiKey", "")),
            )
        except ProviderError as exc:
            return self._write_json(
                {"error": "provider_unavailable", "detail": str(exc)},
                status=HTTPStatus.SERVICE_UNAVAILABLE,
            )
        return self._write_json(result)

    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, format: str, *args) -> None:
        return None

    def _write_json(self, payload: dict, status: HTTPStatus = HTTPStatus.OK) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main() -> None:
    port = int(os.environ.get("PORT", "8000"))
    server = ThreadingHTTPServer(("127.0.0.1", port), LabHandler)
    if SENTINEL.enabled:
        print(SENTINEL.banner(port), flush=True)
    print(f"LLM OWASP lab running on http://127.0.0.1:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
