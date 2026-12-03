import os

from google import genai
from google.genai import types

from .base import AIProvider


class GeminiProvider(AIProvider):
    def __init__(self):
        api_key = os.getenv("AI_API_KEY")

        if not api_key:
            raise ValueError("AI_API_KEY is missing from .env")

        self.model_name = os.getenv(
            "AI_MODEL",
            "gemini-3.5-flash"
        )

        self.client = genai.Client(api_key=api_key)

    def generate(self, prompt: str, json_mode: bool = False) -> str:
        config = types.GenerateContentConfig(
            temperature=0,
            response_mime_type="application/json" if json_mode else "text/plain"
        )

        response = self.client.models.generate_content(
            model=self.model_name,
            contents=prompt,
            config=config
        )
        if not response.text:
            raise RuntimeError("Gemini returned an empty response.")

        return response.text
