"""Flask server for the StoryForge web interface.

Exposes SSE (Server-Sent Events) endpoints so the frontend can display
each pipeline stage in real time as the story is being generated.
"""

from __future__ import annotations

import json
import pathlib
import queue
import threading
import uuid

from dotenv import load_dotenv

load_dotenv()

from flask import Flask, Response, jsonify, render_template, request

from storyforge.models import EventCallback, PipelineEvent, StoryResult
from storyforge.pipeline import StoryPipeline

_ROOT = pathlib.Path(__file__).resolve().parent.parent

app = Flask(
    __name__,
    template_folder=str(_ROOT / "frontend" / "templates"),
    static_folder=str(_ROOT / "frontend" / "static"),
)

_sessions: dict[str, StoryResult] = {}


def _stream_pipeline(run_fn: callable) -> Response:
    """Run *run_fn* in a background thread and stream its events as SSE."""
    event_queue: queue.Queue[dict] = queue.Queue()

    def on_event(event: PipelineEvent) -> None:
        event_queue.put(event.to_dict())

    def background() -> None:
        try:
            run_fn(on_event)
        except Exception as exc:
            event_queue.put({"stage": "error", "message": str(exc), "data": None})

    threading.Thread(target=background, daemon=True).start()

    def stream():
        while True:
            try:
                event = event_queue.get(timeout=180)
            except queue.Empty:
                event = {"stage": "error", "message": "Pipeline timed out.", "data": None}
            yield f"data: {json.dumps(event)}\n\n"
            if event["stage"] in ("complete", "error"):
                break

    return Response(
        stream(),
        mimetype="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/generate", methods=["POST"])
def generate():
    user_request = request.json.get("request", "").strip()
    if not user_request:
        return jsonify({"error": "Empty request"}), 400

    session_id = str(uuid.uuid4())

    def run(on_event: EventCallback) -> None:
        pipeline = StoryPipeline(on_event=on_event)
        result = pipeline.generate(user_request)
        _sessions[session_id] = result
        on_event(PipelineEvent(
            stage="complete",
            message="Story complete!",
            data={**result.to_dict(), "session_id": session_id},
        ))

    return _stream_pipeline(run)


@app.route("/api/revise", methods=["POST"])
def revise():
    data = request.json or {}
    session_id = data.get("session_id", "")
    feedback = data.get("feedback", "").strip()

    if session_id not in _sessions:
        return jsonify({"error": "Session not found"}), 404
    if not feedback:
        return jsonify({"error": "Empty feedback"}), 400

    prev_result = _sessions[session_id]

    def run(on_event: EventCallback) -> None:
        pipeline = StoryPipeline(on_event=on_event)
        result = pipeline.revise(prev_result, feedback)
        _sessions[session_id] = result
        on_event(PipelineEvent(
            stage="complete",
            message="Revision complete!",
            data={**result.to_dict(), "session_id": session_id},
        ))

    return _stream_pipeline(run)


if __name__ == "__main__":
    app.run(debug=True, port=5000, threaded=True)
