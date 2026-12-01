"""Unit tests for the AgriSense Smart Agriculture AI Agent."""

import tempfile
import unittest
from pathlib import Path

from agrisense import AgriSenseAgent
from prompts.prompt_experiments import run_experiments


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


if __name__ == "__main__":
    unittest.main()
