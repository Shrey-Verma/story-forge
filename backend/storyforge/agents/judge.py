from __future__ import annotations

from storyforge.agents.base import BaseAgent
from storyforge.models import JudgeScore, StoryAnalysis
from storyforge.prompts import JUDGE_SYSTEM, JUDGE_USER
from storyforge.utils import parse_json_response


class StoryJudge(BaseAgent):
    """Evaluates a story against a five-dimension quality rubric.

    Scores: age-appropriateness, structure, engagement, safety, and
    educational value.  Returns a ``JudgeScore`` with an overall
    weighted score and actionable improvement suggestions.
    """

    def execute(self, story: str, analysis: StoryAnalysis) -> JudgeScore:
        raw = self._call_llm(
            system_prompt=JUDGE_SYSTEM,
            user_prompt=JUDGE_USER.format(
                category=analysis.category.value,
                theme=analysis.theme,
                story=story,
            ),
            temperature=0.1,
            max_tokens=800,
        )
        return JudgeScore.from_dict(parse_json_response(raw))
