"""
llm_client.py
--------------
Eigenstaendiger LLM-Client fuer dieses Experiment - bewusst KEIN Import aus
agent/llm_provider.py, um komplett unabhaengig von der Haupt-App zu bleiben.

Liest lediglich dieselbe .env-Datei im Projekt-Root ein (nur die
Konfigurationswerte, kein Code-Import), damit keine Keys doppelt gepflegt
werden muessen.
"""

import os
from pathlib import Path

import httpx

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
ENV_PATH = REPO_ROOT / ".env"


def _load_env_file():
    """Laedt Werte aus der Root-.env in os.environ, ohne bestehende Werte zu ueberschreiben."""
    if not ENV_PATH.exists():
        return
    for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, val = line.partition("=")
        os.environ.setdefault(key.strip(), val.strip())


_load_env_file()

# Default: OpenRouter mit demselben kostenlosen Modell wie die Haupt-App.
# Ueber Umgebungsvariable WIKI_CHAT_MODEL uebersteuerbar, falls ein anderes
# Modell getestet werden soll.
MODEL = os.getenv("WIKI_CHAT_MODEL", "openrouter/free")
API_KEY = os.getenv("OPENROUTER_API_KEY", "")
BASE_URL = "https://openrouter.ai/api/v1/chat/completions"

MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY", "")
MISTRAL_EMBED_URL = "https://api.mistral.ai/v1/embeddings"


class LLMError(Exception):
    pass


def chat(messages: list[dict], model: str | None = None) -> str:
    """Einfacher, blockierender Chat-Call. Gibt den Antworttext zurueck."""
    if not API_KEY:
        raise LLMError("OPENROUTER_API_KEY ist nicht gesetzt (siehe .env).")
    response = httpx.post(
        BASE_URL,
        headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"},
        json={"model": model or MODEL, "messages": messages},
        timeout=60.0,
    )
    response.raise_for_status()
    data = response.json()
    return data["choices"][0]["message"]["content"]


def embed(texts: list[str]) -> list[list[float]]:
    """Embeddings ueber die Mistral-API (mistral-embed)."""
    if not MISTRAL_API_KEY:
        raise LLMError("MISTRAL_API_KEY ist nicht gesetzt (siehe .env) - fuer die Embedding-Strategie noetig.")
    response = httpx.post(
        MISTRAL_EMBED_URL,
        headers={"Authorization": f"Bearer {MISTRAL_API_KEY}", "Content-Type": "application/json"},
        json={"model": "mistral-embed", "input": texts},
        timeout=60.0,
    )
    response.raise_for_status()
    data = response.json()
    return [item["embedding"] for item in data["data"]]
