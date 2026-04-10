from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from storyforge.client import LLMClient


class BaseAgent(ABC):
    """Abstract base for all StoryForge agents.

    Provides a shared ``_call_llm`` helper so subclasses only need to
    implement ``execute`` with their domain-specific logic.
    """

    def __init__(self, client: LLMClient) -> None:
        self._client = client

    @abstractmethod
    def execute(self, *args: Any, **kwargs: Any) -> Any:
        ...

    def _call_llm(
        self,
        system_prompt: str,
        user_prompt: str,
        max_tokens: int = 3000,
        temperature: float = 0.1,
    ) -> str:
        return self._client.generate(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            max_tokens=max_tokens,
            temperature=temperature,
        )
