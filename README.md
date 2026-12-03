# AgriSense — Smart Agriculture Agentic AI (LCA Unit I)

An autonomous, goal-oriented **Smart Agriculture AI Agent** built for **Learner-Centric Activity (LCA) – Unit I**.

## Project Structure
- `agrisense/` — Core Agentic AI modules (`agent.py`, `memory.py`, `tools.py`, `llm_client.py`, `models.py`)
- `web/` & `web_server.py` — Precision Agriculture themed interactive web dashboard
- `AgriSense_Agent_Experiments.ipynb` — Executed Jupyter notebook loading `GEMINI_API_KEY` from `.env`
- `.env.example` — Template for optional `GEMINI_API_KEY` configuration
- `prompts/prompt_experiments.py` — Runner comparing **Zero-Shot**, **Role-Based**, and **Structured** prompts
- `main.py` — End-to-end demo and interactive CLI
- `tests/test_agent.py` — Automated unit tests
- `docs/LCA_Unit1_Report.md` — Complete 4–6 page report template (add your Name, Reg. No., Class, Course Code, and output screenshots)

## Quick Start

Launch the **AgriSense Web Dashboard** (recommended):
```bash
python web_server.py
```
Then open `http://127.0.0.1:8000` in your browser.

Run the end-to-end agent demo:
```bash
python main.py
```

Run the interactive CLI:
```bash
python main.py --interactive
```

Run the 3 prompt engineering experiments:
```bash
python -m prompts.prompt_experiments
```

Run unit tests:
```bash
python -m unittest discover -s tests -v
```

*(Optional)* Set `GEMINI_API_KEY` in your environment to use live Gemini API responses instead of the built-in offline simulation.
