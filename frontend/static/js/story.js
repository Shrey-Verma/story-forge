/**
 * story.js — Renders the final story in a "book page" container
 * along with metadata about quality scores and iteration count.
 */

export class StoryDisplay {
    constructor(container) {
        this._container = container;
        this._build();
    }

    show(result) {
        this._titleEl.textContent = result.title;

        const paragraphs = result.story.split("\n\n").filter(p => p.trim());
        this._textEl.innerHTML = paragraphs
            .map(p => `<p>${escapeHtml(p.trim())}</p>`)
            .join("");

        const last = result.judge_scores[result.judge_scores.length - 1];
        if (last) {
            const rounds = result.iterations;
            this._metaEl.innerHTML = `
                <span>Overall: ${last.overall}/5.0</span>
                <span>${rounds} refinement round${rounds !== 1 ? "s" : ""}</span>`;
        } else {
            this._metaEl.innerHTML = "";
        }

        this._container.classList.remove("hidden");
        this._container.scrollIntoView({ behavior: "smooth", block: "start" });
    }

    hide() {
        this._container.classList.add("hidden");
    }

    _build() {
        this._container.innerHTML = `
            <div class="story-book">
                <h2 class="story-title"></h2>
                <div class="story-text"></div>
            </div>
            <div class="story-meta"></div>`;

        this._titleEl = this._container.querySelector(".story-title");
        this._textEl  = this._container.querySelector(".story-text");
        this._metaEl  = this._container.querySelector(".story-meta");
    }
}

function escapeHtml(text) {
    const el = document.createElement("span");
    el.textContent = text;
    return el.innerHTML;
}
