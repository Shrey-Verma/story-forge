/**
 * app.js — Application entry point.
 *
 * Wires the PipelineTracker and StoryDisplay to the DOM and the API
 * layer.  Handles the generate / revise / new-story user flows.
 */

import { generateStory, reviseStory } from "./api.js";
import { PipelineTracker } from "./pipeline.js";
import { StoryDisplay } from "./story.js";

/* ---- DOM refs ---- */
const storyInput      = document.getElementById("story-input");
const generateBtn     = document.getElementById("generate-btn");
const pipelineSection = document.getElementById("pipeline-section");
const storySection    = document.getElementById("story-section");
const feedbackSection = document.getElementById("feedback-section");
const feedbackInput   = document.getElementById("feedback-input");
const reviseBtn       = document.getElementById("revise-btn");
const newStoryBtn     = document.getElementById("new-story-btn");

/* ---- Components ---- */
const pipeline     = new PipelineTracker(pipelineSection);
const storyDisplay = new StoryDisplay(storySection);

let sessionId = null;

/* ---- Event listeners ---- */
generateBtn.addEventListener("click", handleGenerate);
storyInput.addEventListener("keydown", e => {
    if (e.key === "Enter" && !e.shiftKey) {
        e.preventDefault();
        handleGenerate();
    }
});

reviseBtn.addEventListener("click", handleRevise);
feedbackInput.addEventListener("keydown", e => {
    if (e.key === "Enter") handleRevise();
});

newStoryBtn.addEventListener("click", handleNewStory);

document.querySelectorAll(".suggestion").forEach(btn => {
    btn.addEventListener("click", () => {
        storyInput.value = btn.dataset.text;
        storyInput.focus();
    });
});

/* ---- Handlers ---- */

async function handleGenerate() {
    const request = storyInput.value.trim();
    if (!request) return;

    setLoading(true);
    clearError();
    pipeline.reset();
    pipeline.show();
    storyDisplay.hide();
    feedbackSection.classList.add("hidden");

    try {
        await generateStory(request, event => {
            pipeline.handleEvent(event);
            if (event.stage === "complete" && event.data) {
                sessionId = event.data.session_id;
                storyDisplay.show(event.data);
                feedbackSection.classList.remove("hidden");
            }
            if (event.stage === "error") showError(event.message);
        });
    } catch (err) {
        showError(err.message);
    } finally {
        setLoading(false);
    }
}

async function handleRevise() {
    const feedback = feedbackInput.value.trim();
    if (!feedback || !sessionId) return;

    setLoading(true);
    clearError();
    pipeline.reset();
    pipeline.show();

    try {
        await reviseStory(sessionId, feedback, event => {
            pipeline.handleEvent(event);
            if (event.stage === "complete" && event.data) {
                sessionId = event.data.session_id;
                storyDisplay.show(event.data);
                feedbackInput.value = "";
            }
            if (event.stage === "error") showError(event.message);
        });
    } catch (err) {
        showError(err.message);
    } finally {
        setLoading(false);
    }
}

function handleNewStory() {
    storyInput.value = "";
    storyInput.focus();
    pipeline.hide();
    storyDisplay.hide();
    feedbackSection.classList.add("hidden");
    clearError();
    sessionId = null;
}

/* ---- Helpers ---- */

function setLoading(busy) {
    generateBtn.disabled     = busy;
    reviseBtn.disabled       = busy;
    storyInput.disabled      = busy;
    feedbackInput.disabled   = busy;
    generateBtn.textContent  = busy ? "Generating…" : "Generate Story";
}

function showError(msg) {
    clearError();
    const el = document.createElement("div");
    el.className = "error-banner";
    el.textContent = msg;
    document.querySelector("main").prepend(el);
}

function clearError() {
    document.querySelectorAll(".error-banner").forEach(el => el.remove());
}
