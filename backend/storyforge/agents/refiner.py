from __future__ import annotations

from storyforge.agents.base import BaseAgent
from storyforge.models import StoryOutline
from storyforge.prompts import REFINER_SYSTEM, REFINER_USER


class StoryRefiner(BaseAgent):
    """Revises a story based on judge critique or user feedback.

    Preserves characters, setting, and core plot while addressing
    every piece of feedback.
    """

    def execute(self, story: str, feedback: str, outline: StoryOutline) -> str:
        return self._call_llm(
            system_prompt=REFINER_SYSTEM,
            user_prompt=REFINER_USER.format(
                title=outline.title,
                setup=outline.setup,
                conflict=outline.conflict,
                climax=outline.climax,
                resolution=outline.resolution,
                story=story,
                feedback=feedback,
            ),
            temperature=0.6,
            max_tokens=2000,
        )
