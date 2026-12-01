# Learner-Centric Activity (LCA) – Unit I
## Design and Evaluation of a Smart Agriculture AI Agent (`AgriSense`)

**School of Sciences — CHRIST (Deemed to be University), Delhi NCR Campus**

| Student Detail | Value |
| :--- | :--- |
| **Name** | `[YOUR FULL NAME]` |
| **Registration Number** | `[YOUR REGISTRATION NUMBER]` |
| **Class** | `[YOUR CLASS / SECTION]` |
| **Course Code & Title** | `[YOUR COURSE CODE & TITLE]` |
| **GitHub Repository** | https://github.com/Vaibhav007-star/agrisense-agentic-ai-lca1 |

---

## 1. Domain Selection, Problem Statement, Objectives & Expected Outcomes

### 1.1 Selected Domain
**Smart Agriculture** — **AgriSense: Autonomous Precision Irrigation & Crop Health Advisory Agent**

### 1.2 Problem Statement
Smallholder farmers frequently face unpredictable rainfall, groundwater depletion, sudden pest outbreaks, and delayed access to agricultural experts. Conventional static weather apps or fixed-timer irrigation systems cannot dynamically combine real-time soil moisture, crop growth stage, and upcoming weather forecasts. Consequently, farmers either over-irrigate—wasting water and leaching nutrients—or miss early signs of crop stress, reducing overall yield.

### 1.3 Objectives
1. To design a goal-oriented AI agent capable of monitoring farm conditions (soil moisture, weather forecast, crop stage, and farmer-reported symptoms) to make autonomous, context-aware decisions.
2. To integrate a Large Language Model (LLM) with external tools (IoT soil sensors, meteorological APIs, pest knowledge bases, and notification channels) for end-to-end reasoning and planning.
3. To design, execute, and compare three prompt engineering strategies (**Zero-Shot**, **Role-Based**, and **Structured**) for generating accurate, practical agricultural advisories.

### 1.4 Expected Outcomes
* **20–30% water conservation** through rain-aware irrigation scheduling.
* **Timely, organic-first crop health interventions** before pest or nutrient issues escalate.
* **Accessible, plain-language guidance** tailored to smallholder farmers with a continuous feedback loop.

---

## 2. Conceptual Architecture & Agentic AI Components

The **AgriSense** agent is structured around six core Agentic AI components (implemented in the `agrisense/` package):

1. **Reasoning (`AgriSenseAgent.reason`):**
   Evaluates multi-source inputs (e.g., `soil_moisture = 30%`, `rain_probability = 80%`, `crop = Wheat at 45-day tillering stage`) to infer *why* irrigation should be skipped today despite moderate soil dryness, and diagnoses likely causes for reported leaf symptoms.
2. **Planning (`AgriSenseAgent.plan`):**
   Decomposes the high-level goal (*"Maintain optimal crop health while conserving water"*) into an ordered multi-step plan:
   - Step 1: Decide and actuate drip-irrigation valve (`OPEN` or `SKIP`).
   - Step 2: Query the agronomy knowledge base for organic-first remedies.
   - Step 3: Synthesize a farmer-friendly advisory and dispatch an alert.
3. **Memory (`MemoryModule` in `agrisense/memory.py`):**
   - **Short-Term Memory:** Stores current session perceptions, reasoning traces, and active plan steps.
   - **Long-Term Memory:** Persists plot history (`data/farm_memory.json`), soil type, farmer preferences (e.g., organic-first), and historical feedback outcomes across cycles.
4. **Actions / Tool Use (`ToolRegistry` in `agrisense/tools.py`):**
   Executes concrete tool calls: `read_soil_sensors()`, `fetch_weather_forecast()`, `query_pest_knowledge_base()`, `control_irrigation_valve()`, and `send_farmer_alert()`.
5. **Large Language Model Integration (`LLMClient` in `agrisense/llm_client.py`):**
   Acts as the cognitive synthesizer, converting structured sensor readings, weather data, and agronomy facts into concise, actionable natural-language guidance (supporting live Gemini API calls with an offline deterministic fallback).
6. **User Interaction & Feedback Mechanism (`AgriSenseAgent.collect_feedback`):**
   Captures farmer confirmation (*"Did you follow the advisory?"*) and field outcome notes after 48 hours, updating long-term memory so future recommendations improve continuously.

---

## 3. Architecture Diagram & Workflow

```mermaid
flowchart TD
    A["Farm Environment (IoT Soil Sensors, Weather API, Farmer Input)"] --> B["Perception & Input Parser"]
    B --> C{"LLM Cognitive Core (Reasoning & Planning)"}
    D["Memory Module (Short-Term Context & Long-Term Farm History)"] <--> C
    C --> E["Action / Tool Execution"]
    E --> F["Trigger Smart Irrigation Valve"]
    E --> G["Query Pest & Crop Knowledge Base"]
    E --> H["Send Farmer Advisory (App / SMS / Voice)"]
    F --> I["Environment & Farmer Feedback"]
    G --> I
    H --> I
    I -->|"Updates Outcomes & Preferences"| D
```

*(Note: Export this Mermaid diagram as an image using Mermaid Live Editor before converting this report to PDF.)*

---

## 4. Prompt Engineering & Experimentation

All three prompts below are implemented in `prompts/prompt_experiments.py` and tested on the same scenario: **45-day-old wheat crop, yellowing lower leaves, 30% soil moisture, light rain forecast within 24 hours.**

### 4.1 Prompts Used

1. **Zero-Shot Prompt:**
   > `My 45-day-old wheat crop has yellowing lower leaves, soil moisture is 30%, and light rain is expected tomorrow. What should I do?`

2. **Role-Based Prompt:**
   > `Act as an experienced agricultural scientist and precision farming advisor specializing in North Indian wheat cultivation. A farmer's 45-day-old wheat crop has yellowing lower leaves, current soil moisture is 30%, and light rain is forecast within 24 hours. Advise the farmer on irrigation, possible nutrient deficiency, and immediate next steps.`

3. **Structured Prompt:**
   > `Role: Precision Agriculture AI Agent.`
   > `Context: Crop = Wheat (45 days old, tillering stage); Symptom = Yellowing of lower leaves; Soil Moisture = 30%; Weather Forecast = Light rain in 24 hours.`
   > `Task: Analyze the situation step-by-step and provide a practical action plan.`
   > `Constraints: Keep language simple for a smallholder farmer, avoid unnecessary chemical overuse, and account for upcoming rain.`
   > `Output Format: 1. Likely Cause | 2. Irrigation Decision (Yes/No & Why) | 3. Recommended Action Today | 4. Follow-up Check (After 48 hours)`

### 4.2 Actual Output Screenshots
* `[INSERT SCREENSHOT 1: Zero-Shot Prompt Output]`
* `[INSERT SCREENSHOT 2: Role-Based Prompt Output]`
* `[INSERT SCREENSHOT 3: Structured Prompt Output]`

### 4.3 Comparative Evaluation of Prompts

| Criterion | Zero-Shot Prompt | Role-Based Prompt | Structured Prompt |
| :--- | :--- | :--- | :--- |
| **Accuracy** | Moderate; gives generic advice | High; identifies tillering-stage nitrogen deficiency | Very High; stage-aware and rain-adjusted |
| **Relevance** | Moderate | High | Very High |
| **Clarity** | Plain paragraph | Detailed but slightly verbose | Clear numbered format, easy to scan |
| **Completeness** | Misses follow-up checks | Covers cause and next steps | Covers cause, irrigation, action, and 48h follow-up |
| **Practical Usefulness** | Basic | Good for agronomists | Best for direct farmer execution |

---

## 5. Comparative Analysis & Critical Thinking

### 5.1 Traditional AI vs. Conventional AI Assistant vs. Proposed Agentic AI

| Dimension | Traditional AI System (Rule/ML) | Conventional AI Assistant (Chatbot) | Proposed Agentic AI (AgriSense) |
| :--- | :--- | :--- | :--- |
| **Autonomy** | Fixed threshold rules only | Reactive; requires user prompt each turn | Proactive & goal-driven multi-step execution |
| **Tool Integration** | Single fixed sensor loop | Text-only responses | Dynamic APIs (weather, IoT valves, KB, SMS) |
| **Memory** | None | Session-only context | Persistent plot history + short-term context |
| **Adaptability** | Fails on unseen combinations | Cannot execute or verify actions | Re-plans around weather & farmer feedback |

### 5.2 Advantages, Limitations, Ethical Considerations & Applications
* **Advantages:** Reduces water waste, prevents unnecessary fertilizer runoff, and delivers timely expert-level guidance to rural farmers.
* **Limitations:** Relies on sensor accuracy and network availability; ungrounded LLMs risk hallucinating chemical dosages.
* **Ethical Considerations:**
  * *Data Ownership & Privacy:* Farm soil and yield records must remain under farmer control.
  * *Safety & Accountability:* Human-in-the-loop confirmation is required before high-impact chemical or irrigation actions.
  * *Inclusivity:* Voice and regional-language support are essential to bridge the digital divide.
* **Real-World Applications:** Automated greenhouse management, drone-based precision spraying, cold-chain logistics, and crop insurance verification.

---

## 6. Reflection (150–200 Words)

*[Personalize this reflection in your own words before final submission]*

Designing and implementing the **AgriSense** AI agent helped me understand how Agentic AI differs fundamentally from traditional rule-based automation and standard chatbots. By building modular components for reasoning, planning, memory, and tool execution, I observed how an agent can combine soil sensor data with live weather forecasts to make smarter, water-saving decisions—such as skipping irrigation when rain is imminent. One key challenge was crafting prompts that deliver accurate agronomy advice without overwhelming a farmer with technical jargon. Experimenting with zero-shot, role-based, and structured prompts demonstrated that explicit context, constraints, and output formatting dramatically improve clarity, completeness, and practical usefulness. Adding a persistent feedback loop taught me how long-term memory enables continuous improvement across crop cycles, while also highlighting the ethical importance of human-in-the-loop safeguards against unsafe chemical recommendations. Overall, this activity strengthened my practical grasp of LLM-powered agent architectures and prompt engineering.
