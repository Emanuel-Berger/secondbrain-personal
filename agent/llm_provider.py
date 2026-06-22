"""
llm_provider.py
-----------------
Abstrahiert den eigentlichen LLM-Aufruf hinter einer einheitlichen Funktion
'call_llm(messages, tools)', sodass wiki_agent.py nicht wissen muss, ob
OpenRouter oder Mistral direkt dahinter steckt.

Provider und Modell werden zur Laufzeit aus der Datenbank gelesen
(siehe database.get_setting) - eine Aenderung im Webinterface wirkt sich
sofort auf den naechsten Agenten-Lauf aus, kein Neustart noetig.

Beide unterstuetzten Provider sprechen das gleiche OpenAI-kompatible
Format (Endpunkt-Pfad, Request-/Response-Struktur, Tool-Calling-Schema),
weshalb hier nur Base-URL, Header und Modellname unterschiedlich sind -
nicht die Anfragestruktur selbst.
"""

import os
import sys
import time
from pathlib import Path

import httpx

sys.path.append(str(Path(__file__).parent.parent / "backend"))
import database  # noqa: E402

MAX_RETRIES = 3

PROVIDER_CONFIG = {
    "openrouter": {
        "base_url": "https://openrouter.ai/api/v1/chat/completions",
        "api_key_env": "OPENROUTER_API_KEY",
        "default_model": "openrouter/free",
    },
    "mistral": {
        "base_url": "https://api.mistral.ai/v1/chat/completions",
        "api_key_env": "MISTRAL_API_KEY",
        "default_model": "mistral-small-latest",
    },
}


class LLMCallError(Exception):
    """Wird ausgeloest wenn der LLM-Provider auch nach Retries nicht antwortet."""
    pass


def get_active_provider() -> str:
    return database.get_setting("llm_provider", "openrouter")


def get_active_model() -> str:
    provider = get_active_provider()
    default = PROVIDER_CONFIG.get(provider, {}).get("default_model", "")
    return database.get_setting("llm_model", default)


def set_active_provider_and_model(provider: str, model: str | None = None):
    if provider not in PROVIDER_CONFIG:
        raise ValueError(f"Unbekannter Provider '{provider}'. Verfuegbar: {list(PROVIDER_CONFIG)}")
    database.set_setting("llm_provider", provider)
    database.set_setting("llm_model", model or PROVIDER_CONFIG[provider]["default_model"])


def list_available_providers() -> list[dict]:
    """Fuer die Webo-Oberflaeche: zeigt an, welche Provider konfiguriert UND
    per API-Key tatsaechlich nutzbar sind."""
    result = []
    for name, cfg in PROVIDER_CONFIG.items():
        key_present = bool(os.getenv(cfg["api_key_env"], "").strip())
        result.append({
            "name": name,
            "default_model": cfg["default_model"],
            "api_key_configured": key_present,
        })
    return result


def call_llm(messages: list[dict], tools_openai_format: list[dict]) -> dict:
    """
    Ruft den aktuell aktiven Provider auf (OpenRouter oder Mistral) im
    einheitlichen OpenAI-kompatiblen Format. Provider/Modell werden bei
    jedem Aufruf frisch aus der Datenbank gelesen, damit eine Aenderung
    im Webinterface ohne Neustart wirkt.
    """
    provider = get_active_provider()
    model = get_active_model()

    if provider not in PROVIDER_CONFIG:
        raise LLMCallError(f"Unbekannter Provider '{provider}' konfiguriert.")

    cfg = PROVIDER_CONFIG[provider]
    api_key = os.getenv(cfg["api_key_env"], "")

    if not api_key:
        raise LLMCallError(
            f"{cfg['api_key_env']} ist nicht gesetzt. "
            f"Bitte als Umgebungsvariable setzen, bevor Provider '{provider}' genutzt wird."
        )

    last_error = None
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = httpx.post(
                cfg["base_url"],
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": model,
                    "messages": messages,
                    "tools": tools_openai_format,
                },
                timeout=120.0,
            )
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            last_error = e
            if e.response.status_code in (429, 500, 502, 503):
                time.sleep(2 * attempt)
                continue
            raise LLMCallError(
                f"{provider}-Fehler ({e.response.status_code}): {e.response.text}"
            )
        except httpx.RequestError as e:
            last_error = e
            time.sleep(2 * attempt)

    raise LLMCallError(f"{provider} nach {MAX_RETRIES} Versuchen nicht erreichbar: {last_error}")
