"""External tools and actions available to the AgriSense AI Agent."""

from typing import Any

from .models import FarmState, WeatherForecast


class ToolRegistry:
    """Provides simulated IoT, Weather API, Pest Knowledge Base, and Notification tools."""

    PEST_KB: dict[str, dict[str, str]] = {
        "yellowing lower leaves": {
            "likely_cause": "Early Nitrogen (N) deficiency or mild root-zone waterlogging",
            "organic_remedy": "Apply vermicompost tea or neem-coated urea split dose only after checking soil moisture.",
            "precaution": "Do not over-irrigate if rain is expected within 24 hours.",
        },
        "brown rust spots": {
            "likely_cause": "Leaf rust fungal infection (Puccinia triticina)",
            "organic_remedy": "Remove heavily infected leaves and spray neem oil (3 ml/L) in early morning.",
            "precaution": "Escalate to local agronomist if spread exceeds 20% of canopy.",
        },
        "wilting": {
            "likely_cause": "Moisture stress or root rot",
            "organic_remedy": "Inspect root zone before irrigating; apply Trichoderma viride bio-fungicide if roots are dark.",
            "precaution": "Avoid midday irrigation to prevent thermal shock.",
        },
    }

    def read_soil_sensors(self, plot_id: str) -> FarmState:
        """Simulate reading live IoT soil & crop sensors for a plot."""
        return FarmState(
            plot_id=plot_id,
            crop="Wheat",
            crop_stage="Tillering (45 days old)",
            soil_moisture_pct=30.0,
            soil_ph=6.8,
            temperature_c=23.5,
        )

    def fetch_weather_forecast(self, location: str = "Delhi-NCR") -> WeatherForecast:
        """Simulate fetching a 24-hour meteorological forecast."""
        return WeatherForecast(
            location=location,
            rain_probability_pct=80,
            expected_rainfall_mm=14.0,
            summary="Light to moderate rain expected within 24 hours.",
        )

    def query_pest_knowledge_base(self, symptom: str) -> dict[str, str]:
        """Look up agronomy guidance for a reported crop symptom."""
        normalized = symptom.strip().lower()
        for key, entry in self.PEST_KB.items():
            if key in normalized or normalized in key:
                return entry
        return {
            "likely_cause": "Unspecified biotic/abiotic stress",
            "organic_remedy": "Inspect leaf undersides and soil drainage; consult local Krishi Vigyan Kendra (KVK).",
            "precaution": "Avoid broad-spectrum chemical sprays without diagnosis.",
        }

    def control_irrigation_valve(
        self, plot_id: str, action: str, duration_minutes: int = 0
    ) -> dict[str, Any]:
        """Simulate actuating a smart drip-irrigation valve."""
        return {
            "plot_id": plot_id,
            "valve_action": action.upper(),
            "duration_minutes": duration_minutes,
            "status": "executed",
        }

    def send_farmer_alert(self, farmer_name: str, message: str) -> dict[str, str]:
        """Simulate sending an SMS/WhatsApp advisory to the farmer."""
        return {
            "recipient": farmer_name,
            "channel": "SMS/WhatsApp",
            "message": message,
            "status": "delivered",
        }
