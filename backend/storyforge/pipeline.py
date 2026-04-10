from __future__ import annotations

from typing import Optional

from storyforge.agents import (
    RequestAnalyzer,
    StoryArchitect,
    StoryJudge,
    StoryRefiner,
    StoryWriter,
)
from storyforge.client import LLMClient
from storyforge.models import EventCallback, PipelineEvent, StoryResult


class StoryPipeline:
    """Orchestrates the multi-agent story generation pipeline.

    Flow:
        User Request
          -> RequestAnalyzer  (classify + extract structure)
          -> StoryArchitect   (three-act outline)
          -> StoryWriter      (full narrative)
          -> StoryJudge       (rubric evaluation)
          -> StoryRefiner     (if score below threshold, loop back)
          -> Return best version seen

    Every story version is evaluated by the judge, and the pipeline
    always returns the highest-scoring version — so even if all rounds
    fail the threshold the user still gets the best attempt, which is
    always structurally sound (intro, conflict, climax, resolution,
    moral) because every draft is written from the same outline.
    """

    MAX_REFINEMENT_ROUNDS = 2

    def __init__(self, on_event: Optional[EventCallback] = None) -> None:
        self._client = LLMClient()
        self._analyzer = RequestAnalyzer(self._client)
        self._architect = StoryArchitect(self._client)
        self._writer = StoryWriter(self._client)
        self._judge = StoryJudge(self._client)
        self._refiner = StoryRefiner(self._client)
        self._on_event = on_event or (lambda _: None)

    def _emit(self, stage: str, message: str, data: dict | None = None) -> None:
        self._on_event(PipelineEvent(stage=stage, message=message, data=data))

    # ------------------------------------------------------------------
    # Full generation pipeline
    # ------------------------------------------------------------------

    def generate(self, user_request: str) -> StoryResult:
        """Analyse -> outline -> write -> judge/refine loop -> best story."""
        self._emit("analyzing", "Analyzing your story request...")
        analysis = self._analyzer.execute(user_request)
        self._emit(
            "analysis_complete",
            f"Detected: {analysis.category.value} story",
            analysis.to_dict(),
        )

        self._emit("outlining", "Building story outline...")
        outline = self._architect.execute(analysis)
        self._emit(
            "outline_complete",
            f'Outlined: "{outline.title}"',
            outline.to_dict(),
        )

        self._emit("writing", f'Writing "{outline.title}"...')
        story = self._writer.execute(analysis, outline)
        self._emit("draft_complete", "First draft complete", {"story": story})

        # --- Judge / Refine loop ---
        # Up to MAX_REFINEMENT_ROUNDS refinements, with one extra judge
        # pass so every version (including the last refinement) is scored.
        judge_scores: list = []
        best_story = story
        best_score = 0.0

        for round_num in range(self.MAX_REFINEMENT_ROUNDS + 1):
            self._emit(
                "judging",
                f"Evaluating quality (round {round_num + 1})...",
                {"round": round_num + 1},
            )
            verdict = self._judge.execute(story, analysis)
            judge_scores.append(verdict)

            passed = "Passed" if verdict.passes else "Needs work"
            self._emit(
                "judge_complete",
                f"Round {round_num + 1}: {verdict.overall}/5.0 — {passed}",
                verdict.to_dict(),
            )

            if verdict.overall > best_score:
                best_story = story
                best_score = verdict.overall

            if verdict.passes or round_num == self.MAX_REFINEMENT_ROUNDS:
                break

            self._emit(
                "refining",
                f"Refining based on feedback (round {round_num + 1})...",
            )
            story = self._refiner.execute(
                story=story,
                feedback=verdict.format_feedback(),
                outline=outline,
            )
            self._emit("refine_complete", "Refinement complete", {"story": story})

        return StoryResult(
            title=outline.title,
            story=best_story,
            outline=outline,
            analysis=analysis,
            judge_scores=judge_scores,
            iterations=len(judge_scores),
        )

    # ------------------------------------------------------------------
    # User-feedback revision
    # ------------------------------------------------------------------

    def revise(self, result: StoryResult, user_feedback: str) -> StoryResult:
        """Re-write the story incorporating explicit user feedback."""
        self._emit("refining", "Revising story based on your feedback...")
        revised = self._refiner.execute(
            story=result.story,
            feedback=user_feedback,
            outline=result.outline,
        )
        self._emit("refine_complete", "Revision complete", {"story": revised})

        self._emit("judging", "Re-evaluating revised story...")
        verdict = self._judge.execute(revised, result.analysis)
        self._emit(
            "judge_complete",
            f"Score: {verdict.overall}/5.0",
            verdict.to_dict(),
        )

        return StoryResult(
            title=result.title,
            story=revised,
            outline=result.outline,
            analysis=result.analysis,
            judge_scores=result.judge_scores + [verdict],
            iterations=result.iterations + 1,
        )
