"""
question_agent.py
-------------------
Separater Fragen-Agent (eigenes Schema, eigener Werkzeugsatz) - prueft
offene Fragen gegen bestehende Wiki-Seiten und markiert sie als beantwortet,
wenn eine Seite das Thema bereits eindeutig abdeckt.

Bewusst getrennt vom Wiki-Maintainer-Agenten (wiki_agent.py): dieser Agent
SCHREIBT keine Wiki-Inhalte, er bewertet nur bestehende Seiten gegen offene
Fragen. Nutzt denselben Provider/Modell-Mechanismus wie wiki_agent.py
(llm_provider.py, Aenderung im Webinterface wirkt sofort).
"""

import json
from pathlib import Path

from question_tools import TOOL_DEFINITIONS, TOOL_FUNCTIONS
from llm_provider import call_llm, get_active_provider, get_active_model, LLMCallError

SCHEMA_PATH = Path(__file__).parent / "question_schema.md"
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


def run_question_agent() -> dict:
    """
    Fuehrt einen vollstaendigen Fragen-Agenten-Lauf durch.
    Gibt dieselbe Ergebnisstruktur wie wiki_agent.run_agent() zurueck:
    status, summary, actions, error, provider, model.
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
                "Du bist der Fragen-Agent fuer ein persoenliches Second Brain.\n"
                "Halte dich strikt an folgendes Schema:\n\n" + schema
            ),
        },
        {
            "role": "user",
            "content": (
                "Pruefe alle offenen Fragen:\n"
                "1. Liste die offenen Fragen (list_open_questions).\n"
                "2. Liste die existierenden Wiki-Seiten (list_wiki_pages) und lies bei Bedarf "
                "einzelne Seiten (read_wiki_page), um zu pruefen, ob eine Seite eine offene "
                "Frage bereits eindeutig beantwortet.\n"
                "3. Markiere jede eindeutig beantwortete Frage mit resolve_question. "
                "Bei Unsicherheit: Frage lieber offen lassen als falsch zuzuordnen.\n"
                "Fasse am Ende kurz zusammen, welche Fragen du als beantwortet markiert hast und warum."
            ),
        },
    ]

    print(f"--- Fragen-Agent gestartet (Provider: {provider}, Modell: {model}) ---")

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
                if not (message.get("content") or "").strip():
                    # Leere Antwort ohne Tool-Calls ist unerwartet - Diagnose
                    # ausgeben, um zu sehen ob das Modell selbst nichts
                    # zurueckgegeben hat (statt bewusst 'nichts zu tun' zu
                    # entscheiden - das haette Text im 'content' erzeugt).
                    print(f"[Diagnose] Leere Antwort ohne Tool-Calls in Turn {turn+1}. "
                          f"finish_reason={choice.get('finish_reason')!r}, message={message!r}")
                print(f"\n--- Fragen-Agent fertig nach {turn+1} Turn(s) ---")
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
    run_question_agent()
