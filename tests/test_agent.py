"""Unit tests for the AgriSense Smart Agriculture AI Agent."""

import json
import tempfile
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

from agrisense import AgriSenseAgent
from prompts.prompt_experiments import run_experiments
from web_server import AgriSenseHandler


class TestAgriSenseAgent(unittest.TestCase):
    """Verify reasoning, planning, action execution, memory persistence, and prompts."""

    def test_full_cycle_skips_irrigation_before_rain(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            mem_file = Path(tmp_dir) / "memory.json"
            agent = AgriSenseAgent(memory_path=str(mem_file))
            result = agent.run_cycle(
                plot_id="PLOT-A1",
                farmer_name="TestFarmer",
                symptom="yellowing lower leaves",
            )

            self.assertFalse(result["reasoning"]["should_irrigate"])
            steps = result["execution"]["steps"]
            self.assertEqual(len(steps), 3)
            self.assertTrue(all(s.status == "done" for s in steps))
            self.assertEqual(steps[0].result["valve_action"], "SKIP")

            agent.collect_feedback("PLOT-A1", result["execution"]["advisory"], True, "Worked well")
            self.assertTrue(mem_file.exists())
            self.assertEqual(len(agent.memory.long_term["feedback_history"]), 1)

    def test_prompt_experiments_return_all_three(self) -> None:
        outputs = run_experiments()
        self.assertEqual(set(outputs.keys()), {"zero_shot", "role_based", "structured"})
        for text in outputs.values():
            self.assertTrue(len(text.strip()) > 20)

    def test_web_api_endpoints(self) -> None:
        server = ThreadingHTTPServer(("127.0.0.1", 0), AgriSenseHandler)
        port = server.server_address[1]
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/state", timeout=5) as resp:
                state = json.loads(resp.read().decode("utf-8"))
                self.assertIn("llm_mode", state)

            req = urllib.request.Request(
                f"http://127.0.0.1:{port}/api/run-cycle",
                data=json.dumps({"plot_id": "PLOT-A1", "farmer_name": "Ramesh", "symptom": "wilting"}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=5) as resp:
                cycle = json.loads(resp.read().decode("utf-8"))
                self.assertEqual(len(cycle["steps"]), 3)
                self.assertIn("AgriSense Advisory", cycle["advisory"])
        finally:
            server.shutdown()
            server.server_close()


if __name__ == "__main__":
    unittest.main()
