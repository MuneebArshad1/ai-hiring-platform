import os

import httpx

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434").rstrip("/")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "mistral")


def check_ollama() -> tuple[bool, str]:
    try:
        response = httpx.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=8.0)
        response.raise_for_status()
    except Exception as exc:
        return False, (
            f"Ollama API not reachable at {OLLAMA_BASE_URL}. "
            "Open the Ollama app (do NOT use 'ollama run mistral' while screening). "
            f"Details: {exc}"
        )

    tags = response.json().get("models", [])
    installed = {item.get("name", "") for item in tags}
    roots = {name.split(":")[0] for name in installed if name}
    model_root = OLLAMA_MODEL.split(":")[0]

    if OLLAMA_MODEL not in installed and model_root not in roots:
        return False, (
            f"Model '{OLLAMA_MODEL}' not found. Run: ollama pull {OLLAMA_MODEL}"
        )

    return True, "ok"
