import json
import re
from typing import Any


def extract_json(text: str) -> dict[str, Any] | None:
    if not text:
        return None

    stripped = text.strip()

    try:
        parsed = json.loads(stripped)
        if isinstance(parsed, dict):
            return parsed
    except json.JSONDecodeError:
        pass

    fence_match = re.search(r"```(?:json)?\s*([\s\S]*?)```", stripped, re.IGNORECASE)
    if fence_match:
        try:
            parsed = json.loads(fence_match.group(1).strip())
            if isinstance(parsed, dict):
                return parsed
        except json.JSONDecodeError:
            pass

    for match in re.finditer(r"\{[\s\S]*\}", stripped):
        try:
            parsed = json.loads(match.group())
            if isinstance(parsed, dict):
                return parsed
        except json.JSONDecodeError:
            continue

    return None


def crew_output_text(output: Any) -> str:
    if output is None:
        return ""
    if hasattr(output, "raw") and output.raw:
        return str(output.raw)
    if hasattr(output, "json_dict") and output.json_dict:
        return json.dumps(output.json_dict)
    return str(output)
