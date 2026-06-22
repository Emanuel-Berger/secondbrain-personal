"""
wiki_agent.py
--------------
Der Wiki-Maintainer-Agent. Nutzt jetzt llm_provider.py statt eines
fest verdrahteten OpenRouter-Aufrufs - Provider und Modell werden
bei jedem Lauf frisch aus der Datenbank gelesen.
"""

import json
from pathlib import Path

from tools import TOOL_DEFINITIONS, TOOL_FUNCTIONS
from llm_provider import call_llm, get_active_provider, get_active_model, LLMCallError

SCHEMA_PATH = Path(__file__).parent / "schema.md"
MAX_TURNS = 15


def load_schema() -> str:
    return SCHEMA_PATH.read_text(encoding="utf-8")


def _build_openai_tools() -> list[dict]:
    return [
        {
            "type": "function",
            "function": {
                "name": t["name"],
                "description": t["description"],
                "parameters": t["input_schema"],
            },
        }
        for t in TOOL_DEFINITIONS
    ]


def run_agent() -> dict:
    """
    Fuehrt einen vollstaendigen Agentenlauf durch.
    Gibt ein Dict zurueck mit: status, summary, actions, error, provider, model
    """
    schema = load_schema()
    actions_log = []
    provider = get_active_provider()
    model = get_active_model()
    openai_tools = _build_openai_tools()

    messages = [
        {
            "role": "system",
            "content": (
                "Du bist der Wiki-Maintainer-Agent fuer ein persoenliches Second Brain.\n"
                "Halte dich strikt an folgendes Schema:\n\n" + schema
            ),
        },
        {
            "role": "user",
            "content": (
                "Fuehre einen Pflege-Zyklus durch:\n"
                "1. Lies alle Rohnotizen in data/raw/.\n"
                "2. Pruefe welche Konzepte bereits im Wiki existieren.\n"
                "3. Verdichte neue oder noch nicht verarbeitete Notizen zu Wiki-Seiten "
                "gemaess dem Schema-Format - entweder als neue Seite oder als Ergaenzung "
                "einer bestehenden.\n"
                "4. Stelle Verlinkungen zwischen thematisch verwandten Konzepten her.\n"
                "5. Markiere vage Gedanken, die noch nicht zu einem Konzept reichen, "
                "als offene Frage statt eine Seite zu erzwingen.\n"
                "Fasse am Ende kurz zusammen, was du getan hast und warum."
            ),
        },
    ]

    print(f"--- Wiki-Agent gestartet (Provider: {provider}, Modell: {model}) ---")

    try:
        for turn in range(MAX_TURNS):
            result = call_llm(messages, openai_tools)

            if "choices" not in result or not result["choices"]:
                return {
                    "status": "error",
                    "summary": None,
                    "actions": actions_log,
                    "error": f"Unerwartete Antwortstruktur von {provider}: {result}",
                    "provider": provider,
                    "model": model,
                }

            choice = result["choices"][0]
            message = choice["message"]
            messages.append(message)
            tool_calls = message.get("tool_calls")

            if not tool_calls:
                summary = message.get("content", "") or "(keine Zusammenfassung erhalten)"
                print(f"\n--- Agent fertig nach {turn+1} Turn(s) ---")
                print(summary)
                return {
                    "status": "ok",
                    "summary": summary,
                    "actions": actions_log,
                    "error": None,
                    "provider": provider,
                    "model": model,
                }

            for call in tool_calls:
                fn_name = call["function"]["name"]
                try:
                    fn_args = json.loads(call["function"]["arguments"] or "{}")
                except json.JSONDecodeError:
                    fn_args = {}

                print(f"[Turn {turn+1}] {fn_name}({fn_args})")

                fn = TOOL_FUNCTIONS.get(fn_name)
                if fn is None:
                    tool_result = f"Fehler: Unbekanntes Tool '{fn_name}'"
                else:
                    try:
                        tool_result = fn(**fn_args)
                    except Exception as e:
                        tool_result = f"Fehler bei '{fn_name}': {e}"

                actions_log.append({
                    "turn": turn + 1,
                    "tool": fn_name,
                    "args": fn_args,
                    "result": str(tool_result)[:500],
                })

                messages.append({
                    "role": "tool",
                    "tool_call_id": call["id"],
                    "content": str(tool_result),
                })

        return {
            "status": "incomplete",
            "summary": "Maximale Anzahl an Turns erreicht - Agent sicherheitshalber abgebrochen.",
            "actions": actions_log,
            "error": None,
            "provider": provider,
            "model": model,
        }

    except LLMCallError as e:
        return {
            "status": "error",
            "summary": None,
            "actions": actions_log,
            "error": str(e),
            "provider": provider,
            "model": model,
        }


if __name__ == "__main__":
    run_agent()
