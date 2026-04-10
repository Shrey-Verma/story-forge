from __future__ import annotations

import json
import re


def parse_json_response(text: str) -> dict:
    """Extract and parse JSON from an LLM response.

    Handles three common patterns:
    1. Clean JSON string
    2. JSON wrapped in a markdown code fence
    3. JSON object embedded in surrounding prose
    """
    stripped = text.strip()

    try:
        return json.loads(stripped)
    except json.JSONDecodeError:
        pass

    fence_match = re.search(r"```(?:json)?\s*\n?(.*?)\n?\s*```", stripped, re.DOTALL)
    if fence_match:
        try:
            return json.loads(fence_match.group(1).strip())
        except json.JSONDecodeError:
            pass

    brace_match = re.search(r"\{.*}", stripped, re.DOTALL)
    if brace_match:
        try:
            return json.loads(brace_match.group(0))
        except json.JSONDecodeError:
            pass

    raise ValueError(f"Could not parse JSON from LLM response: {stripped[:200]}...")
