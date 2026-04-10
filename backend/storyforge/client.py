from __future__ import annotations

import os

import openai


class LLMClient:
    """Thin wrapper around the OpenAI Chat Completions API.

    Centralises model selection and API key management so that every agent
    goes through a single, auditable call path.
    """

    MODEL = "gpt-3.5-turbo"

    def __init__(self) -> None:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise EnvironmentError(
                "OPENAI_API_KEY not found. Add it to your .env file:\n"
                "  OPENAI_API_KEY=sk-..."
            )
        self._client = openai.OpenAI(api_key=api_key)

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        max_tokens: int = 3000,
        temperature: float = 0.1,
    ) -> str:
        response = self._client.chat.completions.create(
            model=self.MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            max_tokens=max_tokens,
            temperature=temperature,
        )
        return response.choices[0].message.content or ""
