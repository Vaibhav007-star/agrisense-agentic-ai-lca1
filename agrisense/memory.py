"""Memory module managing short-term session context and long-term farm history."""

import json
from pathlib import Path
from typing import Any

from .models import FeedbackRecord


class MemoryModule:
    """Maintains short-term working memory and persistent JSON long-term memory."""

    def __init__(self, storage_path: str | Path = "data/farm_memory.json") -> None:
        self.storage_path = Path(storage_path)
        self.short_term: list[dict[str, Any]] = []
        self.long_term: dict[str, Any] = self._load_long_term()

    def _load_long_term(self) -> dict[str, Any]:
        """Load persistent farm history from disk, or initialize defaults."""
        if self.storage_path.exists():
            with self.storage_path.open("r", encoding="utf-8") as fh:
                return json.load(fh)
        return {
            "plots": {
                "PLOT-A1": {
                    "crop": "Wheat",
                    "soil_type": "Loamy",
                    "preference": "Organic-first remedies; minimize chemical runoff",
                    "past_issues": ["Mild nitrogen deficiency in previous rabi cycle"],
                }
            },
            "feedback_history": [],
        }

    def save_long_term(self) -> None:
        """Persist long-term memory to disk."""
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        with self.storage_path.open("w", encoding="utf-8") as fh:
            json.dump(self.long_term, fh, indent=2)

    def add_short_term(self, role: str, content: str) -> None:
        """Append an event or observation to short-term session memory."""
        self.short_term.append({"role": role, "content": content})

    def get_plot_history(self, plot_id: str) -> dict[str, Any]:
        """Retrieve long-term history for a specific plot."""
        return self.long_term.get("plots", {}).get(plot_id, {})

    def record_feedback(self, feedback: FeedbackRecord) -> None:
        """Store farmer feedback in long-term memory and persist it."""
        self.long_term.setdefault("feedback_history", []).append(
            {
                "timestamp": feedback.timestamp,
                "plot_id": feedback.plot_id,
                "recommendation": feedback.recommendation,
                "farmer_confirmed": feedback.farmer_confirmed,
                "outcome_notes": feedback.outcome_notes,
            }
        )
        self.save_long_term()
