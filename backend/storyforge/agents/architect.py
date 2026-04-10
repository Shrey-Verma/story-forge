from __future__ import annotations

from storyforge.agents.base import BaseAgent
from storyforge.models import StoryAnalysis, StoryOutline
from storyforge.prompts import ARCHITECT_SYSTEM, ARCHITECT_USER
from storyforge.utils import parse_json_response


class StoryArchitect(BaseAgent):
    """Builds a three-act story outline from a ``StoryAnalysis``.

    Producing an outline before writing drastically improves narrative
    coherence compared to a single-shot story prompt.
    """

    def execute(self, analysis: StoryAnalysis) -> StoryOutline:
        raw = self._call_llm(
            system_prompt=ARCHITECT_SYSTEM,
            user_prompt=ARCHITECT_USER.format(
                category=analysis.category.value,
                characters=", ".join(analysis.characters),
                setting=analysis.setting,
                theme=analysis.theme,
                tone=analysis.tone,
            ),
            temperature=0.3,
            max_tokens=800,
        )
        return StoryOutline.from_dict(parse_json_response(raw))
