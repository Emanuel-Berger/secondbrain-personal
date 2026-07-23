"""
conversation_importer.py
--------------------------
Importiert Claude.ai-Konversations-Exports (conversations.json) ins
Second Brain. Segmentiert jeden Chat pro Frage/Antwort-Paar in eine
eigene Rohnotiz - passend zur bestehenden data/raw/-Struktur.

Format des offiziellen Claude.ai-Exports (Settings > Privacy > Export data):
  JSON-Array, jedes Element ein Konversationsobjekt mit:
    - uuid / id           : eindeutige Konversations-ID
    - name / title        : Konversationstitel
    - created_at / updated_at
    - chat_messages / messages : Liste einzelner Nachrichten
        - sender: "human" | "assistant"
        - text  : Nachrichtentext (kann auch content-Blöcke sein)
        - created_at

Da der Export sich zwischen Anthropic-Versionen leicht unterscheiden kann
(chat_messages vs messages, text vs content-Array), wird robust gegen
mehrere Varianten geparst.

Segmentierung: JEDES Human->Assistant Paar wird eine eigene Datei in
data/raw/, benannt nach Konversation + Paar-Index + Zeitstempel.
Kompletter Inhalt bleibt erhalten, inklusive Code-Bloecken (keine Filterung).

Aufruf ausschliesslich manuell - entweder per CLI (siehe unten) oder ueber
den Upload-Button unter /imports im Webinterface. Kein Hintergrund-Watcher,
bewusst analog zum Duplikat-Scanner/Neo4j-Sync/Fragen-Agent: teure/folgenreiche
Aktionen (hier: potenziell hunderte neue Rohnotizen) sollen nie unbeaufsichtigt
im Hintergrund laufen.

Dedup: Ein erneuter Export (z.B. naechste Woche) enthaelt idR. den kompletten
bisherigen Verlauf erneut. Damit bereits importierte Paare nicht doppelt als
Rohnotiz landen, wird pro Paar ein Hash ueber Frage+Antwort-Text gebildet und
in der 'imported_pairs'-Tabelle (database.py) gegen bereits importierte Hashes
geprueft - unabhaengig von Dateiname/Chunk-Aufteilung/Konversations-Umbenennung.
Bewusst OHNE den Titel im Hash, damit ein umbenannter Chat nicht als 'neu' gilt.
"""

import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent / "backend"))
import database  # noqa: E402

RAW_DIR = Path(__file__).parent.parent / "data" / "raw"

# Nur dateisystem-sichere Zeichen fuer IDs/Slugs, die in Dateinamen landen -
# verhindert Pfad-Traversal ueber manipulierte 'id'/'uuid'-Felder im Export.
_SAFE_CHARS = re.compile(r"[^a-z0-9]+")


def _slugify(text: str, max_len: int = 40) -> str:
    """Wandelt einen Titel in einen dateisystem-sicheren Slug."""
    text = re.sub(r"[^\w\s-]", "", text.lower())
    text = re.sub(r"[\s_-]+", "-", text).strip("-")
    return text[:max_len] or "chat"


def _content_hash(human_text: str, assistant_text: str) -> str:
    """
    Hash ueber den eigentlichen Dialog-Inhalt (Frage+Antwort), bewusst OHNE
    den Konversationstitel - eine Umbenennung des Chats soll ein bereits
    importiertes Paar nicht wieder als 'neu' erscheinen lassen.
    """
    combined = f"{human_text}\n---\n{assistant_text}"
    return hashlib.sha256(combined.encode("utf-8")).hexdigest()


def _safe_id(value: str, max_len: int = 8) -> str:
    """
    Saeubert eine Konversations-ID auf reine [a-z0-9]-Zeichen, bevor sie in
    einen Dateinamen einfliesst. Ohne diese Saeuberung koennte eine
    manipulierte 'id'/'uuid' (z.B. '../../..') aus data/raw/ ausbrechen.
    """
    cleaned = _SAFE_CHARS.sub("", str(value).lower())
    return cleaned[:max_len] or "conv"


def _extract_text(message: dict) -> str:
    """
    Extrahiert den Textinhalt einer Nachricht.
    Unterstuetzt sowohl das einfache 'text'-Feld als auch das
    strukturierte 'content'-Array-Format (neuere Export-Varianten).
    """
    if "text" in message and message["text"]:
        return message["text"]

    content = message.get("content", [])
    if isinstance(content, str):
        return content

    if isinstance(content, list):
        parts = []
        for block in content:
            if isinstance(block, dict):
                if block.get("type") == "text":
                    parts.append(block.get("text", ""))
                elif "text" in block:
                    parts.append(block["text"])
            elif isinstance(block, str):
                parts.append(block)
        return "\n".join(p for p in parts if p)

    return ""


def _get_messages(conversation: dict) -> list[dict]:
    """Liest die Nachrichtenliste, egal ob chat_messages oder messages."""
    return conversation.get("chat_messages") or conversation.get("messages") or []


def _get_sender(message: dict) -> str:
    """Normalisiert das Sender-Feld auf 'human' oder 'assistant'."""
    sender = message.get("sender") or message.get("role") or ""
    sender = sender.lower()
    if sender in ("human", "user"):
        return "human"
    if sender in ("assistant", "claude"):
        return "assistant"
    return sender


def _parse_timestamp(value: str | None) -> datetime:
    """Parst einen ISO-Zeitstempel, faellt auf 'jetzt' zurueck falls ungueltig."""
    if not value:
        return datetime.utcnow()
    try:
        # Claude-Exports nutzen meist ISO 8601 mit 'Z'
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (ValueError, AttributeError):
        return datetime.utcnow()


def _pair_messages(messages: list[dict]) -> list[tuple[dict, dict]]:
    """
    Gruppiert Nachrichten in Human->Assistant Paare.
    Aufeinanderfolgende Nachrichten desselben Senders werden
    zusammengefasst (falls z.B. mehrere Assistant-Blöcke hintereinander
    im Export stehen).
    """
    pairs = []
    current_human = None
    current_assistant_parts = []

    def flush():
        nonlocal current_human, current_assistant_parts
        if current_human is not None and current_assistant_parts:
            pairs.append((current_human, {
                "text": "\n\n".join(current_assistant_parts),
                "created_at": current_human.get("created_at"),
            }))
        current_human = None
        current_assistant_parts = []

    for msg in messages:
        sender = _get_sender(msg)
        text = _extract_text(msg).strip()
        if not text:
            continue

        if sender == "human":
            flush()  # vorheriges Paar abschliessen falls unvollstaendig
            current_human = msg
        elif sender == "assistant" and current_human is not None:
            current_assistant_parts.append(text)

    flush()  # letztes Paar nicht vergessen
    return pairs


def import_conversation(conversation: dict) -> dict:
    """
    Importiert eine einzelne Konversation, ein Rohnotiz-File pro neuem
    Frage/Antwort-Paar. Paare, deren Inhalt (Frage+Antwort, ohne Titel)
    bereits frueher importiert wurde, werden uebersprungen statt erneut
    geschrieben - siehe Modul-Docstring zum Dedup-Mechanismus.

    Gibt {'written': [...Pfade...], 'skipped': N} zurueck.
    """
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    title = conversation.get("name") or conversation.get("title") or "Chat"
    conv_id = _safe_id(conversation.get("uuid") or conversation.get("id") or "conv")
    slug = _slugify(title)

    messages = _get_messages(conversation)
    pairs = _pair_messages(messages)

    written = []
    skipped = 0
    for i, (human_msg, assistant_msg) in enumerate(pairs, start=1):
        human_text = _extract_text(human_msg).strip()
        assistant_text = assistant_msg["text"].strip()

        if not human_text or not assistant_text:
            continue

        content_hash = _content_hash(human_text, assistant_text)
        if database.is_pair_imported(content_hash):
            skipped += 1
            continue

        ts = _parse_timestamp(human_msg.get("created_at"))
        timestamp_str = ts.strftime("%Y%m%d-%H%M%S")

        filename = f"import-{timestamp_str}-{slug}-{conv_id}-{i:03d}.md"
        filepath = RAW_DIR / filename

        # Kompletter Inhalt inkl. Code-Bloecke - keine Filterung
        content = (
            f"# {title} (Teil {i})\n\n"
            f"Importiert aus Chat-Export · Konversation {conv_id} · "
            f"{ts.strftime('%Y-%m-%d %H:%M')}\n\n"
            f"## Frage\n\n{human_text}\n\n"
            f"## Antwort\n\n{assistant_text}\n"
        )

        filepath.write_text(content, encoding="utf-8")
        database.mark_pair_imported(content_hash, conv_id)
        written.append(filepath)

    return {"written": written, "skipped": skipped}


def import_export_data(data) -> dict:
    """
    Importiert bereits geparste Export-Daten (dict fuer eine einzelne
    Konversation, oder list fuer mehrere). Kernlogik, unabhaengig davon
    ob die Daten von Datei oder Datei-Upload stammen.
    """
    conversations = data if isinstance(data, list) else [data]

    total_notes = 0
    total_skipped = 0
    errors = []

    for conv in conversations:
        if not isinstance(conv, dict):
            continue
        try:
            result = import_conversation(conv)
            total_notes += len(result["written"])
            total_skipped += result["skipped"]
        except Exception as e:
            title = conv.get("name") or conv.get("title") or "unbekannt"
            errors.append(f"Konversation '{title}': {e}")

    return {
        "status": "ok" if not errors else "partial",
        "error": "; ".join(errors) if errors else None,
        "conversations": len(conversations),
        "notes_written": total_notes,
        "notes_skipped": total_skipped,
    }


def import_export_file(export_path: Path) -> dict:
    """
    Importiert eine komplette Export-Datei (conversations.json,
    kann ein Array mehrerer Konversationen oder eine einzelne sein).

    Gibt eine Zusammenfassung zurueck: Anzahl Konversationen,
    Anzahl geschriebener Notizen, Fehler.
    """
    try:
        data = json.loads(export_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as e:
        return {
            "status": "error",
            "error": f"Datei konnte nicht als JSON gelesen werden: {e}",
            "conversations": 0,
            "notes_written": 0,
            "notes_skipped": 0,
        }
    return import_export_data(data)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Nutzung: python conversation_importer.py <pfad-zur-export.json>")
        sys.exit(1)

    path = Path(sys.argv[1])
    if not path.exists():
        print(f"Datei nicht gefunden: {path}")
        sys.exit(1)

    # Bei CLI-Nutzung existiert 'imported_pairs' evtl. noch nicht (die
    # Web-App ruft init_db() beim Start auf, ein Skript-Aufruf nicht).
    database.init_db()

    result = import_export_file(path)
    print(f"Status: {result['status']}")
    print(f"Konversationen: {result['conversations']}")
    print(f"Notizen geschrieben: {result['notes_written']}")
    print(f"Bereits importiert (übersprungen): {result.get('notes_skipped', 0)}")
    if result["error"]:
        print(f"Fehler: {result['error']}")
