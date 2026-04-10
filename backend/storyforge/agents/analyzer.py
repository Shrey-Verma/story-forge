from __future__ import annotations

from storyforge.agents.base import BaseAgent
from storyforge.models import StoryAnalysis
from storyforge.prompts import ANALYZER_SYSTEM, ANALYZER_USER
from storyforge.utils import parse_json_response


class RequestAnalyzer(BaseAgent):
    """Classifies a user's story request and extracts structured elements.

    Returns a ``StoryAnalysis`` containing the detected category,
    characters, setting, theme, and tone.
    """

    def execute(self, user_request: str) -> StoryAnalysis:
        raw = self._call_llm(
            system_prompt=ANALYZER_SYSTEM,
            user_prompt=ANALYZER_USER.format(request=user_request),
            temperature=0.1,
            max_tokens=500,
        )
        return StoryAnalysis.from_dict(parse_json_response(raw))
