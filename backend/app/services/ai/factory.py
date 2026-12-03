
import os

from .gemini import GeminiProvider


def get_ai_provider():
    provider = os.getenv("AI_PROVIDER", "gemini").lower()

    if provider == "gemini":
        return GeminiProvider()

    raise ValueError(f"Unsupported AI provider: {provider}")
