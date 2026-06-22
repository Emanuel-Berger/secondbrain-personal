"""
tools.py
---------
Werkzeuge (Tools), die der Wiki-Maintainer-Agent nutzen kann.
Jedes Tool ist bewusst klein und einzeln nachvollziehbar - der Agent
kombiniert sie selbst je nach Situation.
"""

import os
import sys
from pathlib import Path
from datetime import datetime

# Backend-Module wiederverwenden (Datenbank)
sys.path.append(str(Path(__file__).parent.parent / "backend"))
import database  # noqa: E402

BASE_DIR = Path(__file__).parent.parent / "data"
RAW_DIR = BASE_DIR / "raw"
WIKI_DIR = BASE_DIR / "wiki"


def save_note(content: str) -> str:
    """
    Speichert eine neue Rohnotiz mit Zeitstempel in data/raw/.
    Wird vom Backend direkt beim Erfassen einer Notiz aufgerufen
    (nicht vom Agenten selbst - der Agent liest nur).
    """
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    path = RAW_DIR / f"{timestamp}.md"
    path.write_text(content, encoding="utf-8")
    return str(path)


def read_raw_sources(only_unprocessed: bool = False) -> str:
    """
    Liest alle Rohnotizen aus data/raw/ und gibt sie gesammelt zurück,
    chronologisch sortiert (älteste zuerst).
    """
    contents = []
    for file in sorted(RAW_DIR.glob("*.md")):
        contents.append(f"=== {file.name} ===\n{file.read_text(encoding='utf-8')}")
    return "\n\n".join(contents) if contents else "(keine Rohnotizen vorhanden)"


def list_wiki_pages() -> str:
    """Listet alle existierenden Wiki-Seiten mit ihren Konzept-Slugs."""
    pages = [f.stem for f in sorted(WIKI_DIR.glob("*.md"))]
    return ", ".join(pages) if pages else "(noch keine Wiki-Seiten vorhanden)"


def read_wiki_page(topic: str) -> str:
    """Liest eine bestehende Wiki-Seite, falls vorhanden."""
    path = WIKI_DIR / f"{topic}.md"
    if not path.exists():
        return f"(Wiki-Seite '{topic}' existiert noch nicht)"
    return path.read_text(encoding="utf-8")


def write_wiki_page(topic: str, content: str) -> str:
    """
    Schreibt (oder überschreibt) eine Wiki-Seite.
    Markiert sie als 'geändert' für den nachfolgenden Sync-Job -
    der tatsächliche Embedding-Vorgang läuft separat (sync_job.py),
    damit der Agent keinen direkten Zugriff auf die Vektordatenbank braucht.
    """
    WIKI_DIR.mkdir(parents=True, exist_ok=True)
    path = WIKI_DIR / f"{topic}.md"
    path.write_text(content, encoding="utf-8")
    return f"Wiki-Seite 'data/wiki/{topic}.md' wurde geschrieben ({len(content)} Zeichen)."


def flag_open_question(topic: str, description: str) -> str:
    """
    Markiert eine offene Frage / unklaren Gedanken, der noch nicht
    abschließend zu Wissen verdichtet werden konnte. Taucht im Dashboard
    als "offene Punkte" auf, die der Nutzer selbst noch einmal aufgreifen sollte.
    """
    opt_id = database.create_optimization(
        opt_type="knowledge_gap",
        topic=topic,
        description=description,
    )
    return f"Offene Frage protokolliert (ID {opt_id}): {description}"


def link_concepts(topic_a: str, topic_b: str) -> str:
    """
    Verlinkt zwei bestehende Wiki-Seiten gegenseitig (ergänzt 'verknuepft_mit'
    im Front-Matter beider Seiten, falls noch nicht vorhanden).
    """
    import re

    def add_link(path: Path, target: str) -> bool:
        if not path.exists():
            return False
        text = path.read_text(encoding="utf-8")
        match = re.search(r"verknuepft_mit:\s*\[(.*?)\]", text)
        if not match:
            return False
        existing = [s.strip() for s in match.group(1).split(",") if s.strip()]
        if target in existing:
            return True  # bereits verlinkt
        existing.append(target)
        new_line = f"verknuepft_mit: [{', '.join(existing)}]"
        new_text = text[:match.start()] + new_line + text[match.end():]
        path.write_text(new_text, encoding="utf-8")
        return True

    path_a = WIKI_DIR / f"{topic_a}.md"
    path_b = WIKI_DIR / f"{topic_b}.md"
    ok_a = add_link(path_a, topic_b)
    ok_b = add_link(path_b, topic_a)

    if not ok_a or not ok_b:
        return f"Verlinkung unvollständig: '{topic_a}' existiert={ok_a}, '{topic_b}' existiert={ok_b}"
    return f"'{topic_a}' und '{topic_b}' wurden gegenseitig verlinkt."


# Tool-Registry für den Agenten-Aufruf (OpenAI-kompatibles Function-Calling-Format)
TOOL_DEFINITIONS = [
    {
        "name": "read_raw_sources",
        "description": "Liest alle Rohnotizen aus data/raw/, chronologisch sortiert.",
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
        "name": "write_wiki_page",
        "description": "Schreibt oder aktualisiert eine Wiki-Seite gemäß dem Schema-Format.",
        "input_schema": {
            "type": "object",
            "properties": {
                "topic": {"type": "string"},
                "content": {"type": "string"},
            },
            "required": ["topic", "content"],
        },
    },
    {
        "name": "flag_open_question",
        "description": "Markiert eine offene Frage oder einen unklaren Gedanken, der noch nicht zu Wissen verdichtet werden konnte.",
        "input_schema": {
            "type": "object",
            "properties": {
                "topic": {"type": "string"},
                "description": {"type": "string"},
            },
            "required": ["topic", "description"],
        },
    },
    {
        "name": "link_concepts",
        "description": "Verlinkt zwei bestehende Wiki-Seiten gegenseitig, wenn sie thematisch zusammenhängen.",
        "input_schema": {
            "type": "object",
            "properties": {
                "topic_a": {"type": "string"},
                "topic_b": {"type": "string"},
            },
            "required": ["topic_a", "topic_b"],
        },
    },
]

# Mapping Name -> Funktion, für den Dispatch im Agenten-Loop
TOOL_FUNCTIONS = {
    "read_raw_sources": read_raw_sources,
    "list_wiki_pages": list_wiki_pages,
    "read_wiki_page": read_wiki_page,
    "write_wiki_page": write_wiki_page,
    "flag_open_question": flag_open_question,
    "link_concepts": link_concepts,
}
