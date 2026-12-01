"""Prompt engineering experimentation script for Zero-Shot, Role-Based, and Structured prompts."""

from agrisense.llm_client import LLMClient

ZERO_SHOT_PROMPT = (
    "My 45-day-old wheat crop has yellowing lower leaves, soil moisture is 30%, "
    "and light rain is expected tomorrow. What should I do?"
)

ROLE_BASED_PROMPT = (
    "Act as an experienced agricultural scientist and precision farming advisor specializing "
    "in North Indian wheat cultivation. A farmer's 45-day-old wheat crop has yellowing lower "
    "leaves, current soil moisture is 30%, and light rain is forecast within 24 hours. "
    "Advise the farmer on irrigation, possible nutrient deficiency, and immediate next steps."
)

STRUCTURED_PROMPT = """Role: Precision Agriculture AI Agent.
Context: Crop = Wheat (45 days old, tillering stage); Symptom = Yellowing of lower leaves; Soil Moisture = 30%; Weather Forecast = Light rain in 24 hours.
Task: Analyze the situation step-by-step and provide a practical action plan.
Constraints: Keep language simple for a smallholder farmer, avoid unnecessary chemical overuse, and account for upcoming rain.
Output Format:
1. Likely Cause
2. Irrigation Decision (Yes/No & Why)
3. Recommended Action Today
4. Follow-up Check (After 48 hours)"""

FALLBACK_OUTPUTS = {
    "zero_shot": (
        "Yellowing leaves in wheat can be caused by nitrogen deficiency or overwatering. "
        "Since rain is expected tomorrow, wait before watering and consider applying fertilizer."
    ),
    "role_based": (
        "At 45 days (tillering stage), yellowing of lower leaves typically indicates early Nitrogen "
        "deficiency. Because soil moisture is 30% and light rain is expected within 24 hours, "
        "do not irrigate today. After the rain, apply a measured split dose of nitrogen or "
        "vermicompost tea and monitor leaf color."
    ),
    "structured": (
        "1. Likely Cause: Early Nitrogen (N) deficiency common during active tillering.\n"
        "2. Irrigation Decision: NO — Soil moisture is 30% and rain is forecast in 24 hours; "
        "irrigate only if rain does not occur and moisture drops below 25%.\n"
        "3. Recommended Action Today: Hold irrigation; prepare a light organic vermicompost "
        "tea or split nitrogen top-dressing to apply right after tomorrow's rain.\n"
        "4. Follow-up Check (After 48 hours): Inspect new leaf growth and verify soil drainage."
    ),
}


def run_experiments() -> dict[str, str]:
    """Execute all 3 prompt strategies and return their responses."""
    client = LLMClient()
    prompts = {
        "zero_shot": ZERO_SHOT_PROMPT,
        "role_based": ROLE_BASED_PROMPT,
        "structured": STRUCTURED_PROMPT,
    }
    results: dict[str, str] = {}
    for name, prompt in prompts.items():
        results[name] = client.generate(prompt, FALLBACK_OUTPUTS[name])
    return results


if __name__ == "__main__":
    mode = "LIVE GEMINI API" if LLMClient().is_live else "OFFLINE SIMULATION"
    print(f"=== AgriSense Prompt Engineering Experiments ({mode}) ===\n")
    outputs = run_experiments()
    for technique, response in outputs.items():
        print(f"--- {technique.upper()} ---")
        print(response)
        print()
