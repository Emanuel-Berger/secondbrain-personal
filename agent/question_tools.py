"""
question_tools.py
-------------------
Werkzeuge fuer den separaten Fragen-Agenten (question_agent.py).

Anders als der Wiki-Maintainer-Agent (tools.py) SCHREIBT dieser Agent keine
Wiki-Inhalte - er bewertet nur, ob offene Fragen durch bestehende Wiki-Seiten
bereits beantwortet sind. 'list_wiki_pages'/'read_wiki_page' werden bewusst
aus tools.py wiederverwendet statt dupliziert.
"""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent / "backend"))
import database  # noqa: E402

from tools import WIKI_DIR, list_wiki_pages, read_wiki_page  # noqa: E402,F401


def list_open_questions() -> str:
    """Listet alle offenen (noch nicht beantworteten) Fragen mit ID, Thema und Beschreibung."""
    pending = database.get_all_questions_by_status().get("pending", [])
    if not pending:
        return "(keine offenen Fragen vorhanden)"
    lines = [
        f"- ID: {q['id']} | Thema: {q['topic'] or '(ohne Thema)'} | "
        f"Beschreibung: {q['description']}"
        for q in pending
    ]
    return "\n".join(lines)


def resolve_question(question_id: str, wiki_topic: str) -> str:
    """
    Markiert eine offene Frage als beantwortet durch eine bestehende Wiki-Seite.
    Prueft vorher, dass die angegebene Wiki-Seite tatsaechlich existiert -
    sonst bleibt die Frage unangetastet offen.
    """
    if not (WIKI_DIR / f"{wiki_topic}.md").exists():
        return f"Fehler: Wiki-Seite '{wiki_topic}' existiert nicht - Frage bleibt offen."
    database.resolve_optimization(question_id, wiki_topic)
    return f"Frage {question_id} als beantwortet markiert (durch '{wiki_topic}')."


# Tool-Registry fuer den Agenten-Aufruf (OpenAI-kompatibles Function-Calling-Format)
TOOL_DEFINITIONS = [
    {
        "name": "list_open_questions",
        "description": "Listet alle offenen Fragen (Wissensluecken) mit ID, Thema und Beschreibung.",
        "input_schema": {"type": "object", "properties": {}},
    },
    {
        "name": "list_wiki_pages",
        "description": "Listet alle existierenden Wiki-Konzept-Slugs auf.",
        "input_schema": {"type": "object", "properties": {}},
    },
    {
        "name": "read_wiki_page",
        "description": "Liest eine bestehende Wiki-Seite anhand ihres Konzept-Slugs.",
        "input_schema": {
            "type": "object",
            "properties": {"topic": {"type": "string"}},
            "required": ["topic"],
        },
    },
    {
        "name": "resolve_question",
        "description": (
            "Markiert eine offene Frage als beantwortet, wenn eine bestehende "
            "Wiki-Seite sie eindeutig abdeckt."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "question_id": {"type": "string"},
                "wiki_topic": {"type": "string"},
            },
            "required": ["question_id", "wiki_topic"],
        },
    },
]

# Mapping Name -> Funktion, fuer den Dispatch im Agenten-Loop
TOOL_FUNCTIONS = {
    "list_open_questions": list_open_questions,
    "list_wiki_pages": list_wiki_pages,
    "read_wiki_page": read_wiki_page,
    "resolve_question": resolve_question,
}
