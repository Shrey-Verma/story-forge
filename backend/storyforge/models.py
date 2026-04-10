from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Callable


class StoryCategory(Enum):
    ADVENTURE = "adventure"
    FANTASY = "fantasy"
    FRIENDSHIP = "friendship"
    HUMOR = "humor"
    MORAL = "moral"
    MYSTERY = "mystery"
    ANIMAL = "animal"

    @classmethod
    def from_string(cls, value: str) -> StoryCategory:
        normalized = value.lower().strip()
        for member in cls:
            if member.value == normalized:
                return member
        return cls.ADVENTURE


@dataclass
class StoryAnalysis:
    category: StoryCategory
    characters: list[str]
    setting: str
    theme: str
    tone: str

    @classmethod
    def from_dict(cls, data: dict) -> StoryAnalysis:
        return cls(
            category=StoryCategory.from_string(data.get("category", "adventure")),
            characters=data.get("characters", ["a brave young hero"]),
            setting=data.get("setting", "a magical land"),
            theme=data.get("theme", "friendship and courage"),
            tone=data.get("tone", "warm and gentle"),
        )

    def to_dict(self) -> dict:
        return {
            "category": self.category.value,
            "characters": self.characters,
            "setting": self.setting,
            "theme": self.theme,
            "tone": self.tone,
        }


@dataclass
class StoryOutline:
    title: str
    setup: str
    conflict: str
    climax: str
    resolution: str
    moral: str | None = None

    @classmethod
    def from_dict(cls, data: dict) -> StoryOutline:
        return cls(
            title=data.get("title", "A Bedtime Story"),
            setup=data.get("setup", ""),
            conflict=data.get("conflict", ""),
            climax=data.get("climax", ""),
            resolution=data.get("resolution", ""),
            moral=data.get("moral"),
        )

    def to_dict(self) -> dict:
        return {
            "title": self.title,
            "setup": self.setup,
            "conflict": self.conflict,
            "climax": self.climax,
            "resolution": self.resolution,
            "moral": self.moral,
        }


@dataclass
class JudgeScore:
    age_appropriateness: int
    story_structure: int
    engagement: int
    safety: int
    educational_value: int
    overall: float
    feedback: str
    suggestions: list[str]

    @property
    def passes(self) -> bool:
        return self.overall >= 3.5

    def format_feedback(self) -> str:
        lines = [self.feedback]
        if self.suggestions:
            lines.append("\nSuggestions for improvement:")
            for i, suggestion in enumerate(self.suggestions, 1):
                lines.append(f"  {i}. {suggestion}")
        return "\n".join(lines)

    @classmethod
    def from_dict(cls, data: dict) -> JudgeScore:
        safety = _clamp(data.get("safety", 3))
        age = _clamp(data.get("age_appropriateness", 3))
        engagement = _clamp(data.get("engagement", 3))
        structure = _clamp(data.get("story_structure", 3))
        edu = _clamp(data.get("educational_value", 3))

        overall = data.get("overall")
        if overall is None:
            overall = (
                safety * 0.25
                + age * 0.20
                + engagement * 0.25
                + structure * 0.15
                + edu * 0.15
            )

        return cls(
            age_appropriateness=age,
            story_structure=structure,
            engagement=engagement,
            safety=safety,
            educational_value=edu,
            overall=round(float(overall), 2),
            feedback=data.get("feedback", ""),
            suggestions=data.get("suggestions", []),
        )

    def to_dict(self) -> dict:
        return {
            "age_appropriateness": self.age_appropriateness,
            "story_structure": self.story_structure,
            "engagement": self.engagement,
            "safety": self.safety,
            "educational_value": self.educational_value,
            "overall": self.overall,
            "feedback": self.feedback,
            "suggestions": self.suggestions,
            "passes": self.passes,
        }


def _clamp(value, lo: int = 1, hi: int = 5) -> int:
    try:
        return max(lo, min(hi, int(value)))
    except (TypeError, ValueError):
        return lo


@dataclass
class StoryResult:
    title: str
    story: str
    outline: StoryOutline
    analysis: StoryAnalysis
    judge_scores: list[JudgeScore] = field(default_factory=list)
    iterations: int = 0

    @property
    def final_score(self) -> JudgeScore | None:
        return self.judge_scores[-1] if self.judge_scores else None

    def to_dict(self) -> dict:
        return {
            "title": self.title,
            "story": self.story,
            "outline": self.outline.to_dict(),
            "analysis": self.analysis.to_dict(),
            "judge_scores": [s.to_dict() for s in self.judge_scores],
            "iterations": self.iterations,
        }


@dataclass
class PipelineEvent:
    """Structured event emitted by the pipeline at each stage transition."""

    stage: str
    message: str
    data: dict | None = None

    def to_dict(self) -> dict:
        return {"stage": self.stage, "message": self.message, "data": self.data}


EventCallback = Callable[[PipelineEvent], None]
