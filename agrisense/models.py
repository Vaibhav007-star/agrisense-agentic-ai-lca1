"""Data models for the AgriSense Smart Agriculture AI Agent."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass
class FarmState:
    """Represents current farm and sensor conditions for a plot."""

    plot_id: str
    crop: str
    crop_stage: str
    soil_moisture_pct: float
    soil_ph: float
    temperature_c: float
    symptom_reported: str = ""


@dataclass
class WeatherForecast:
    """Represents short-term weather forecast data."""

    location: str
    rain_probability_pct: int
    expected_rainfall_mm: float
    summary: str


@dataclass
class PlanStep:
    """Represents a single step in the agent's execution plan."""

    step_number: int
    description: str
    tool_name: str
    status: str = "pending"
    result: Any = None


@dataclass
class FeedbackRecord:
    """Represents farmer feedback stored in long-term memory."""

    timestamp: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))
    plot_id: str = ""
    recommendation: str = ""
    farmer_confirmed: bool = False
    outcome_notes: str = ""
