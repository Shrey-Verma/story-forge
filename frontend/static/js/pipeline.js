/**
 * pipeline.js — Renders the five-stage pipeline stepper and the
 * expandable detail cards that appear as each stage completes.
 */

const STAGES = [
    { id: "analyzing", label: "Analyze" },
    { id: "outlining", label: "Outline" },
    { id: "writing",   label: "Write"   },
    { id: "judging",   label: "Judge"   },
    { id: "refining",  label: "Refine"  },
];

const EVENT_TO_STAGE = {
    analyzing:        "analyzing",
    analysis_complete: "analyzing",
    outlining:        "outlining",
    outline_complete: "outlining",
    writing:          "writing",
    draft_complete:   "writing",
    judging:          "judging",
    judge_complete:   "judging",
    refining:         "refining",
    refine_complete:  "refining",
};

export class PipelineTracker {
    constructor(container) {
        this._container = container;
        this._stepperEl = null;
        this._detailsEl = null;
        this._build();
    }

    /* ---- public API ---- */

    handleEvent(event) {
        const stageId = EVENT_TO_STAGE[event.stage];
        if (!stageId) return;

        const isComplete = event.stage.endsWith("_complete");
        const stageEl = this._stepperEl.querySelector(`[data-stage="${stageId}"]`);
        if (!stageEl) return;

        if (isComplete) {
            stageEl.classList.remove("active");
            stageEl.classList.add("complete");
            if (event.data) this._addDetailCard(stageId, event);
        } else {
            this._stepperEl.querySelectorAll(".pipeline-stage.active")
                .forEach(el => el.classList.remove("active"));
            stageEl.classList.remove("complete");
            stageEl.classList.add("active");
        }
    }

    reset() {
        this._build();
    }

    show() {
        this._container.classList.remove("hidden");
    }

    hide() {
        this._container.classList.add("hidden");
    }

    /* ---- internal ---- */

    _build() {
        this._container.innerHTML = "";

        this._stepperEl = document.createElement("div");
        this._stepperEl.className = "pipeline-stepper";

        STAGES.forEach((stage, i) => {
            const node = document.createElement("div");
            node.className = "pipeline-stage";
            node.dataset.stage = stage.id;
            node.innerHTML = `
                <div class="stage-dot"></div>
                <div class="stage-label">${stage.label}</div>`;
            this._stepperEl.appendChild(node);

            if (i < STAGES.length - 1) {
                const conn = document.createElement("div");
                conn.className = "stage-connector";
                this._stepperEl.appendChild(conn);
            }
        });

        this._detailsEl = document.createElement("div");
        this._detailsEl.className = "pipeline-details";

        this._container.appendChild(this._stepperEl);
        this._container.appendChild(this._detailsEl);
    }

    _addDetailCard(stageId, event) {
        const card = document.createElement("div");
        card.className = "detail-card";
        card.innerHTML = this._renderDetail(stageId, event);
        this._detailsEl.appendChild(card);
        requestAnimationFrame(() => card.classList.add("visible"));
    }

    _renderDetail(stageId, event) {
        const d = event.data;
        switch (stageId) {
            case "analyzing": return this._renderAnalysis(d);
            case "outlining": return this._renderOutline(d);
            case "judging":   return this._renderJudge(d);
            case "writing":
                return `<div class="detail-header">First Draft</div>
                        <div class="detail-body">Draft complete — awaiting quality review.</div>`;
            case "refining":
                return `<div class="detail-header">Story Refined</div>
                        <div class="detail-body">Revised based on feedback.</div>`;
            default: return "";
        }
    }

    _renderAnalysis(d) {
        return `
            <div class="detail-header">Story Analysis</div>
            <div class="detail-body">
                <div class="detail-row"><span class="detail-label">Category</span><span class="tag">${esc(d.category)}</span></div>
                <div class="detail-row"><span class="detail-label">Characters</span><span>${esc(d.characters.join(", "))}</span></div>
                <div class="detail-row"><span class="detail-label">Setting</span><span>${esc(d.setting)}</span></div>
                <div class="detail-row"><span class="detail-label">Theme</span><span>${esc(d.theme)}</span></div>
                <div class="detail-row"><span class="detail-label">Tone</span><span>${esc(d.tone)}</span></div>
            </div>`;
    }

    _renderOutline(d) {
        const moral = d.moral
            ? `<div class="outline-section"><strong>Moral:</strong> ${esc(d.moral)}</div>`
            : "";
        return `
            <div class="detail-header">Outline: "${esc(d.title)}"</div>
            <div class="detail-body">
                <div class="outline-section"><strong>Setup:</strong> ${esc(d.setup)}</div>
                <div class="outline-section"><strong>Conflict:</strong> ${esc(d.conflict)}</div>
                <div class="outline-section"><strong>Climax:</strong> ${esc(d.climax)}</div>
                <div class="outline-section"><strong>Resolution:</strong> ${esc(d.resolution)}</div>
                ${moral}
            </div>`;
    }

    _renderJudge(d) {
        const bar = (label, val) => {
            const pct = (val / 5) * 100;
            return `
                <div class="score-row">
                    <span class="score-label">${label}</span>
                    <div class="score-bar-track">
                        <div class="score-bar-fill" style="width:${pct}%"></div>
                    </div>
                    <span class="score-value">${val}/5</span>
                </div>`;
        };
        const icon = d.passes ? "&#10003;" : "&#10007;";
        return `
            <div class="detail-header">Quality: ${d.overall}/5.0 ${icon}</div>
            <div class="detail-body">
                ${bar("Age-fit",      d.age_appropriateness)}
                ${bar("Structure",    d.story_structure)}
                ${bar("Engagement",   d.engagement)}
                ${bar("Safety",       d.safety)}
                ${bar("Educational",  d.educational_value)}
                <div class="judge-feedback">${esc(d.feedback)}</div>
            </div>`;
    }
}

/* HTML-escape helper */
function esc(text) {
    const el = document.createElement("span");
    el.textContent = String(text);
    return el.innerHTML;
}
