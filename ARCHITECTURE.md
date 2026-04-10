# StoryForge — Architecture

## System Block Diagram

```mermaid
flowchart TD
    A["User Story Request"] --> B["Request Analyzer<br/><i>temp 0.1</i>"]
    B -- "StoryAnalysis JSON<br/>{category, characters, setting, theme, tone}" --> C["Story Architect<br/><i>temp 0.3</i>"]
    C -- "StoryOutline JSON<br/>{title, setup, conflict, climax, resolution, moral}" --> D["Story Writer<br/><i>temp 0.8</i>"]
    D -- "Draft story text" --> E["LLM Judge<br/><i>temp 0.1</i>"]
    E -- "Score >= 3.5 → pass" --> G["Present Story to User"]
    E -- "Score < 3.5 + feedback" --> F["Story Refiner<br/><i>temp 0.6</i>"]
    F -- "Revised story" --> E
    G --> H{"User choice"}
    H -- "Request changes" --> I["Story Refiner"]
    I -- "Revised story" --> J["LLM Judge<br/>re-evaluation"]
    J --> G
    H -- "New story" --> A
    H -- "Exit" --> K(["Goodbye!"])
```

## Text Diagram (for non-Mermaid renderers)

```
User Request
     │
     ▼
┌──────────────────┐
│ Request Analyzer │──► StoryAnalysis { category, characters, setting, theme, tone }
│    (temp 0.1)    │
└────────┬─────────┘
         ▼
┌──────────────────┐
│ Story Architect  │──► StoryOutline { title, setup, conflict, climax, resolution, moral }
│    (temp 0.3)    │
└────────┬─────────┘
         ▼
┌──────────────────┐
│  Story Writer    │──► Full narrative text (500-800 words)
│    (temp 0.8)    │
└────────┬─────────┘
         ▼                                          ┌────────────────┐
┌──────────────────┐    score < 3.5            ┌───►│ Story Refiner  │
│    LLM Judge     │──────────────────────────┘    │   (temp 0.6)   │
│    (temp 0.1)    │   scores + suggestions        └───────┬────────┘
└────────┬─────────┘   (max 2 rounds)                      │
         │◄────────────── revised story ────────────────────┘
         │ score >= 3.5  OR  best-of-3
         ▼
┌──────────────────┐
│  Present Story    │
│   to User         │
└────────┬─────────┘
         │
    ┌────┼────┐
    ▼    ▼    ▼
 Changes  New  Exit
    │    Story
    ▼      │
 Refiner   └──► back to Request Analyzer
    │
    ▼
 Re-judge ──► Present
```

## Module Structure

```
main.py                      Minimal CLI entry (assignment skeleton)
pyproject.toml               Poetry config — single venv at project root
.env                         OPENAI_API_KEY (git-ignored)

backend/
├── server.py                Flask web server with SSE streaming endpoints
└── storyforge/              Core library (framework-agnostic)
    ├── __init__.py          Package exports (StoryPipeline, StoryResult)
    ├── client.py            OpenAI API wrapper (gpt-3.5-turbo)
    ├── models.py            Dataclasses, enums, PipelineEvent, serialisation
    ├── prompts.py           All prompt templates with category-specific guidance
    ├── utils.py             JSON extraction from LLM responses
    ├── pipeline.py          Orchestrator — chains agents, manages refinement loop
    └── agents/
        ├── __init__.py      Agent exports
        ├── base.py          Abstract base with shared LLM call logic
        ├── analyzer.py      Classifies request → StoryAnalysis
        ├── architect.py     Builds three-act outline → StoryOutline
        ├── writer.py        Writes full story with category-aware style
        ├── judge.py         5-dimension rubric evaluation → JudgeScore
        └── refiner.py       Revises story from judge / user feedback

frontend/
├── templates/
│   └── index.html           Single-page shell with semantic HTML
└── static/
    ├── css/
    │   └── styles.css       Dark bedtime theme, pipeline stepper, book-page story
    └── js/
        ├── app.js           Entry point — wires components to DOM and API
        ├── api.js           SSE streaming client (generate + revise)
        ├── pipeline.js      Pipeline stage tracker with animated detail cards
        └── story.js         Story "book page" renderer with metadata
```

## Key Design Decisions

| Decision | Rationale |
|---|---|
| **Outline-first generation** | Writing from a structured outline produces far more coherent narratives than a single-shot prompt. |
| **Category-specific guidance** | Each story category (adventure, fantasy, humor …) gets tailored stylistic instructions in the writer prompt. |
| **Weighted rubric scoring** | Safety and engagement weighted highest (0.25 each) — most important for bedtime stories. |
| **Best-of-N refinement** | Up to 2 refinements + 3 total judge passes. Every version is scored; the highest-scoring version is returned. Even if all rounds fail the threshold, the story retains full structure (intro → conflict → climax → resolution → moral) because every draft is based on the same outline. |
| **Defensive JSON parsing** | LLMs sometimes wrap JSON in code fences or prose; the parser handles all common patterns. |
| **Temperature tuning per agent** | Analytical agents (analyzer, judge) use low temps for consistency; creative agents (writer) use higher temps for variety. |
| **SSE event streaming** | The pipeline emits structured `PipelineEvent` objects. The web UI renders each stage live; the CLI just prints messages. Same pipeline, two frontends. |
| **Progress callback injection** | Pipeline reports progress through an injected `EventCallback`, keeping it fully decoupled from any presentation layer. |

## Running

### Setup
```bash
cp .env.example .env          # then add your OpenAI key to .env
poetry install                 # creates .venv/ and installs all deps
```

### CLI
```bash
poetry run python main.py
```

### Web UI
```bash
poetry run python backend/server.py
# Open http://localhost:5000
```
