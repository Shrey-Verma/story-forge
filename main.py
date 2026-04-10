"""
StoryForge — A multi-agent bedtime story generator for ages 5-10.

Before submitting the assignment, describe here in a few sentences what you would
have built next if you spent 2 more hours on this project:

1. Text-to-speech integration (OpenAI TTS API) so the tool can read stories aloud
   with expressive narration — turning it into a genuine bedtime companion.
2. Story illustration generation via DALL-E: a cover image and 2-3 scene
   illustrations to accompany each story.
3. A persistent story library (SQLite) that saves favourites, letting children
   revisit stories they loved.
4. Few-shot example injection per category — curate 2-3 exemplar openings for each
   category to prime the writer for even richer output.
"""

import sys

from dotenv import load_dotenv

load_dotenv()

from storyforge import StoryPipeline
from storyforge.models import PipelineEvent


def main() -> None:
    pipeline = StoryPipeline(
        on_event=lambda e: print(f"  -> {e.message}"),
    )

    user_input = input("What kind of story would you like to hear? ")
    result = pipeline.generate(user_input)
    print(f"\n{result.story}")


if __name__ == "__main__":
    main()
