"""Core Agentic AI orchestrator implementing Reasoning, Planning, Memory, and Actions."""

from typing import Any

from .llm_client import LLMClient
from .memory import MemoryModule
from .models import FarmState, FeedbackRecord, PlanStep, WeatherForecast
from .tools import ToolRegistry


class AgriSenseAgent:
    """Goal-oriented Smart Agriculture AI Agent."""

    def __init__(self, memory_path: str = "data/farm_memory.json") -> None:
        self.memory = MemoryModule(storage_path=memory_path)
        self.tools = ToolRegistry()
        self.llm = LLMClient()

    def perceive(self, plot_id: str, farmer_symptom: str) -> tuple[FarmState, WeatherForecast]:
        """Collect sensor state, farmer observation, and live weather forecast."""
        farm_state = self.tools.read_soil_sensors(plot_id)
        farm_state.symptom_reported = farmer_symptom
        weather = self.tools.fetch_weather_forecast()

        self.memory.add_short_term(
            "perception",
            f"Plot={plot_id}, Moisture={farm_state.soil_moisture_pct}%, "
            f"RainProb={weather.rain_probability_pct}%, Symptom='{farmer_symptom}'",
        )
        return farm_state, weather

    def reason(
        self, farm_state: FarmState, weather: WeatherForecast, plot_history: dict[str, Any]
    ) -> dict[str, Any]:
        """Analyze multi-source context to decide irrigation and crop-health strategy."""
        should_irrigate = (
            farm_state.soil_moisture_pct < 25.0 and weather.rain_probability_pct < 50
        )
        irrigation_reason = (
            "Soil moisture is critically low and no significant rain is expected."
            if should_irrigate
            else (
                f"Skip irrigation: soil moisture is {farm_state.soil_moisture_pct}% and "
                f"rain probability is {weather.rain_probability_pct}% ({weather.expected_rainfall_mm} mm)."
            )
        )

        kb_advice = self.tools.query_pest_knowledge_base(farm_state.symptom_reported)
        preference = plot_history.get("preference", "Balanced sustainable practice")

        reasoning_summary = {
            "should_irrigate": should_irrigate,
            "irrigation_reason": irrigation_reason,
            "kb_advice": kb_advice,
            "farmer_preference": preference,
        }
        self.memory.add_short_term("reasoning", str(reasoning_summary))
        return reasoning_summary

    def plan(self, farm_state: FarmState, reasoning: dict[str, Any]) -> list[PlanStep]:
        """Create an ordered multi-step action plan."""
        valve_desc = (
            "Open drip irrigation valve for 25 minutes"
            if reasoning["should_irrigate"]
            else "Keep drip irrigation valve CLOSED to conserve water before rain"
        )
        steps = [
            PlanStep(1, valve_desc, "control_irrigation_valve"),
            PlanStep(
                2,
                f"Retrieve organic-first advisory for '{farm_state.symptom_reported}'",
                "query_pest_knowledge_base",
            ),
            PlanStep(
                3,
                "Generate farmer-friendly advisory via LLM and send SMS/WhatsApp alert",
                "send_farmer_alert",
            ),
        ]
        self.memory.add_short_term("plan", [s.description for s in steps])
        return steps

    def execute_plan(
        self,
        plot_id: str,
        farmer_name: str,
        farm_state: FarmState,
        weather: WeatherForecast,
        reasoning: dict[str, Any],
        steps: list[PlanStep],
    ) -> dict[str, Any]:
        """Execute each planned step using registered tools and LLM synthesis."""
        for step in steps:
            if step.tool_name == "control_irrigation_valve":
                action = "OPEN" if reasoning["should_irrigate"] else "SKIP"
                duration = 25 if reasoning["should_irrigate"] else 0
                step.result = self.tools.control_irrigation_valve(plot_id, action, duration)
                step.status = "done"
            elif step.tool_name == "query_pest_knowledge_base":
                step.result = reasoning["kb_advice"]
                step.status = "done"
            elif step.tool_name == "send_farmer_alert":
                advisory = self._synthesize_advisory(farm_state, weather, reasoning)
                step.result = self.tools.send_farmer_alert(farmer_name, advisory)
                step.status = "done"

        return {
            "plot_id": plot_id,
            "steps": steps,
            "advisory": steps[-1].result["message"],
        }

    def _synthesize_advisory(
        self,
        farm_state: FarmState,
        weather: WeatherForecast,
        reasoning: dict[str, Any],
    ) -> str:
        """Use LLM (or offline structured template) to craft a clear farmer message."""
        kb = reasoning["kb_advice"]
        prompt = (
            f"Crop: {farm_state.crop} ({farm_state.crop_stage}). "
            f"Soil moisture: {farm_state.soil_moisture_pct}%. "
            f"Weather: {weather.summary} ({weather.rain_probability_pct}% chance). "
            f"Symptom: {farm_state.symptom_reported}. "
            f"Diagnosis: {kb['likely_cause']}. Remedy: {kb['organic_remedy']}. "
            f"Irrigation decision: {reasoning['irrigation_reason']}. "
            "Write a concise 4-point advisory for a smallholder farmer."
        )
        fallback = (
            f"[AgriSense Advisory - {farm_state.plot_id}]\n"
            f"1. Likely Cause: {kb['likely_cause']}\n"
            f"2. Irrigation: {reasoning['irrigation_reason']}\n"
            f"3. Action Today: {kb['organic_remedy']}\n"
            f"4. Follow-up: {kb['precaution']} Re-check leaves in 48 hours."
        )
        return self.llm.generate(prompt, fallback)

    def collect_feedback(
        self, plot_id: str, recommendation: str, confirmed: bool, notes: str
    ) -> FeedbackRecord:
        """Record farmer feedback into long-term memory for continuous improvement."""
        record = FeedbackRecord(
            plot_id=plot_id,
            recommendation=recommendation,
            farmer_confirmed=confirmed,
            outcome_notes=notes,
        )
        self.memory.record_feedback(record)
        return record

    def run_cycle(
        self, plot_id: str = "PLOT-A1", farmer_name: str = "Ramesh", symptom: str = "yellowing lower leaves"
    ) -> dict[str, Any]:
        """Run a full Perception -> Reasoning -> Planning -> Action cycle."""
        history = self.memory.get_plot_history(plot_id)
        farm_state, weather = self.perceive(plot_id, symptom)
        reasoning = self.reason(farm_state, weather, history)
        steps = self.plan(farm_state, reasoning)
        execution = self.execute_plan(plot_id, farmer_name, farm_state, weather, reasoning, steps)
        return {
            "farm_state": farm_state,
            "weather": weather,
            "reasoning": reasoning,
            "execution": execution,
        }
