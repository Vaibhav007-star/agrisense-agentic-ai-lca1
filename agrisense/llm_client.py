"""LLM integration layer with optional Gemini API support and offline fallback."""

import json
import os
import urllib.error
import urllib.request
from typing import Optional


class LLMClient:
    """Cognitive LLM wrapper supporting live Gemini API calls or deterministic offline mode."""

    def __init__(self, model: str = "gemini-2.0-flash") -> None:
        self.model = model
        self.api_key: Optional[str] = os.environ.get("GEMINI_API_KEY")

    @property
    def is_live(self) -> bool:
        """Return True if a live Gemini API key is configured."""
        return bool(self.api_key)

    def generate(self, prompt: str, fallback_response: str) -> str:
        """Send prompt to Gemini API if configured; otherwise return the structured fallback."""
        if not self.api_key:
            return fallback_response

        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self.model}:generateContent?key={self.api_key}"
        )
        payload = json.dumps(
            {"contents": [{"parts": [{"text": prompt}]}]}
        ).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return data["candidates"][0]["content"]["parts"][0]["text"]
        except (urllib.error.URLError, KeyError, IndexError, TimeoutError):
            return fallback_response
