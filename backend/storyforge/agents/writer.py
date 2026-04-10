from __future__ import annotations

from storyforge.agents.base import BaseAgent
from storyforge.models import StoryAnalysis, StoryOutline
from storyforge.prompts import CATEGORY_GUIDANCE, WRITER_SYSTEM, WRITER_USER


class StoryWriter(BaseAgent):
    """Writes a full bedtime story from an analysis and outline.

    Uses category-specific stylistic guidance and a higher temperature
    to encourage creative, engaging prose.
    """

    def execute(self, analysis: StoryAnalysis, outline: StoryOutline) -> str:
        guidance = CATEGORY_GUIDANCE.get(
            analysis.category.value,
            CATEGORY_GUIDANCE["adventure"],
        )
        moral_line = f"Moral: {outline.moral}" if outline.moral else ""

        return self._call_llm(
            system_prompt=WRITER_SYSTEM.format(category_guidance=guidance),
            user_prompt=WRITER_USER.format(
                title=outline.title,
                setup=outline.setup,
                conflict=outline.conflict,
                climax=outline.climax,
                resolution=outline.resolution,
                moral_line=moral_line,
            ),
            temperature=0.8,
            max_tokens=2000,
        )
