"""CLI entry point for running the AgriSense Smart Agriculture AI Agent."""

import argparse

from agrisense import AgriSenseAgent


def run_demo() -> None:
    """Run an end-to-end demonstration of the AgriSense Agentic AI cycle."""
    agent = AgriSenseAgent()
    mode = "LIVE LLM" if agent.llm.is_live else "OFFLINE SIMULATION"
    print(f"=== AgriSense Smart Agriculture AI Agent ({mode}) ===\n")

    result = agent.run_cycle(
        plot_id="PLOT-A1",
        farmer_name="Ramesh",
        symptom="yellowing lower leaves",
    )

    state = result["farm_state"]
    weather = result["weather"]
    print(f"[Perception] Crop: {state.crop} ({state.crop_stage}) | Moisture: {state.soil_moisture_pct}%")
    print(f"[Perception] Weather: {weather.summary} ({weather.rain_probability_pct}% chance)\n")

    print("[Planning & Actions]")
    for step in result["execution"]["steps"]:
        print(f"  Step {step.step_number} [{step.status.upper()}]: {step.description}")

    print("\n[Generated Farmer Advisory]")
    print(result["execution"]["advisory"])

    feedback = agent.collect_feedback(
        plot_id="PLOT-A1",
        recommendation=result["execution"]["advisory"],
        confirmed=True,
        notes="Farmer skipped irrigation; light rain occurred next morning.",
    )
    print(f"\n[Memory Updated] Feedback saved at {feedback.timestamp} (confirmed={feedback.farmer_confirmed})")


def run_interactive() -> None:
    """Interactive mode allowing the user to enter a symptom and record feedback."""
    agent = AgriSenseAgent()
    plot_id = input("Plot ID [PLOT-A1]: ").strip() or "PLOT-A1"
    farmer = input("Farmer Name [Ramesh]: ").strip() or "Ramesh"
    symptom = input("Observed Symptom [yellowing lower leaves]: ").strip() or "yellowing lower leaves"

    result = agent.run_cycle(plot_id=plot_id, farmer_name=farmer, symptom=symptom)
    print("\n" + result["execution"]["advisory"] + "\n")

    confirmed_raw = input("Did you follow this advisory? (y/n) [y]: ").strip().lower() or "y"
    notes = input("Outcome notes: ").strip() or "No additional notes."
    agent.collect_feedback(
        plot_id=plot_id,
        recommendation=result["execution"]["advisory"],
        confirmed=(confirmed_raw == "y"),
        notes=notes,
    )
    print("Feedback recorded in long-term memory.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="AgriSense Smart Agriculture AI Agent")
    parser.add_argument("--interactive", action="store_true", help="Run in interactive CLI mode")
    args = parser.parse_args()

    if args.interactive:
        run_interactive()
    else:
        run_demo()
