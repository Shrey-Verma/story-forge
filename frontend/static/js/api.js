/**
 * api.js — Thin API layer for communicating with the StoryForge backend.
 *
 * Both endpoints return SSE (Server-Sent Events) streams.  We parse them
 * with a generic helper and expose two domain-specific functions.
 */

async function streamSSE(url, body, onEvent) {
    const response = await fetch(url, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
    });

    if (!response.ok) {
        const err = await response.json().catch(() => ({}));
        throw new Error(err.error || `Server error ${response.status}`);
    }

    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";

    while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const parts = buffer.split("\n\n");
        buffer = parts.pop() || "";

        for (const part of parts) {
            const line = part.trim();
            if (!line.startsWith("data: ")) continue;
            try {
                onEvent(JSON.parse(line.slice(6)));
            } catch {
                console.error("Failed to parse SSE payload:", line);
            }
        }
    }
}

export function generateStory(request, onEvent) {
    return streamSSE("/api/generate", { request }, onEvent);
}

export function reviseStory(sessionId, feedback, onEvent) {
    return streamSSE("/api/revise", { session_id: sessionId, feedback }, onEvent);
}
