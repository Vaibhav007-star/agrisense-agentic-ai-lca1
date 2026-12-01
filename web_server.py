"""Lightweight HTTP server exposing AgriSense AI Agent APIs and the web dashboard."""

import json
from dataclasses import asdict
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from agrisense import AgriSenseAgent
from prompts.prompt_experiments import (
    ROLE_BASED_PROMPT,
    STRUCTURED_PROMPT,
    ZERO_SHOT_PROMPT,
    run_experiments,
)

WEB_DIR = Path(__file__).parent / "web"
AGENT = AgriSenseAgent()


class AgriSenseHandler(SimpleHTTPRequestHandler):
    """Serves static web assets and JSON API endpoints for AgriSense."""

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, directory=str(WEB_DIR), **kwargs)

    def _send_json(self, payload: Any, status: int = HTTPStatus.OK) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0"))
        if length == 0:
            return {}
        raw = self.rfile.read(length).decode("utf-8")
        return json.loads(raw)

    def do_GET(self) -> None:
        if self.path == "/favicon.ico":
            self.send_response(HTTPStatus.NO_CONTENT)
            self.end_headers()
            return
        if self.path == "/api/state":
            self._send_json(
                {
                    "llm_mode": "LIVE GEMINI API" if AGENT.llm.is_live else "OFFLINE SIMULATION",
                    "memory": AGENT.memory.long_term,
                }
            )
            return
        if self.path == "/api/prompts":
            outputs = run_experiments()
            self._send_json(
                {
                    "mode": "LIVE GEMINI API" if AGENT.llm.is_live else "OFFLINE SIMULATION",
                    "prompts": {
                        "zero_shot": ZERO_SHOT_PROMPT,
                        "role_based": ROLE_BASED_PROMPT,
                        "structured": STRUCTURED_PROMPT,
                    },
                    "outputs": outputs,
                }
            )
            return
        super().do_GET()

    def do_POST(self) -> None:
        try:
            data = self._read_json_body()
        except json.JSONDecodeError:
            self._send_json({"error": "Invalid JSON body"}, status=HTTPStatus.BAD_REQUEST)
            return

        if self.path == "/api/run-cycle":
            plot_id = str(data.get("plot_id") or "PLOT-A1").strip()
            farmer_name = str(data.get("farmer_name") or "Ramesh").strip()
            symptom = str(data.get("symptom") or "yellowing lower leaves").strip()

            result = AGENT.run_cycle(plot_id=plot_id, farmer_name=farmer_name, symptom=symptom)
            self._send_json(
                {
                    "farm_state": asdict(result["farm_state"]),
                    "weather": asdict(result["weather"]),
                    "reasoning": result["reasoning"],
                    "steps": [asdict(step) for step in result["execution"]["steps"]],
                    "advisory": result["execution"]["advisory"],
                    "short_term_memory": AGENT.memory.short_term[-6:],
                }
            )
            return

        if self.path == "/api/feedback":
            record = AGENT.collect_feedback(
                plot_id=str(data.get("plot_id") or "PLOT-A1"),
                recommendation=str(data.get("recommendation") or ""),
                confirmed=bool(data.get("confirmed", True)),
                notes=str(data.get("notes") or "Confirmed via AgriSense Web UI"),
            )
            self._send_json(
                {
                    "saved": asdict(record),
                    "feedback_history": AGENT.memory.long_term.get("feedback_history", []),
                }
            )
            return

        self._send_json({"error": "Not found"}, status=HTTPStatus.NOT_FOUND)


def run_server(host: str = "127.0.0.1", port: int = 8000) -> None:
    """Start the AgriSense web server."""
    server = ThreadingHTTPServer((host, port), AgriSenseHandler)
    print(f"AgriSense Web Dashboard running at http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down AgriSense server.")
    finally:
        server.server_close()


if __name__ == "__main__":
    run_server()
