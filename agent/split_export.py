"""
split_export.py
-----------------
Teilt einen grossen Claude.ai-Export (conversations.json) in mehrere kleinere
Chunk-Dateien auf, je mit maximal '--max-pairs' Frage/Antwort-Paaren -
konversationsuebergreifend, damit auch eine einzelne sehr lange Konversation
zuverlaessig aufgeteilt wird (nicht nur nach Anzahl Konversationen).

Grund: wiki_agent.read_raw_sources() liest bei jedem Lauf ALLE Rohnotizen in
einem einzigen LLM-Prompt (kein Chunking) - ein kompletter Export auf einmal
importiert kann das Context-/Kostenlimit sprengen.

Die resultierenden Chunk-Dateien sind selbst wieder gueltige Claude.ai-Export-
Dateien (gleiche chat_messages-Struktur) und koennen nacheinander ueber
/imports hochgeladen werden - zwischen den Uploads den Wiki-Agenten laufen
lassen, damit jeweils nur ein ueberschaubarer Batch neuer Rohnotizen im
Kontext landet.

Aufruf:
  python split_export.py conversations.json --max-pairs 20
  python split_export.py conversations.json --max-pairs 20 --out-dir chunks/
"""

import argparse
import json
from pathlib import Path

from conversation_importer import _get_messages, _pair_messages, _extract_text


def _flatten_pairs(conversations: list[dict]) -> list[dict]:
    """
    Baut eine flache, geordnete Liste aller gueltigen Frage/Antwort-Paare,
    jede mit Verweis auf die Ursprungskonversation - ueber dieselbe
    Pairing-Logik wie der echte Importer (conversation_importer.py), damit
    die Aufteilung 1:1 dem entspricht, was spaeter tatsaechlich importiert wuerde.
    """
    units = []
    for conv in conversations:
        if not isinstance(conv, dict):
            continue
        conv_meta = {
            "uuid": conv.get("uuid") or conv.get("id"),
            "name": conv.get("name") or conv.get("title") or "Chat",
        }
        messages = _get_messages(conv)
        for human_msg, assistant_msg in _pair_messages(messages):
            human_text = _extract_text(human_msg).strip()
            assistant_text = assistant_msg["text"].strip()
            if not human_text or not assistant_text:
                continue
            units.append({
                "conv": conv_meta,
                "human_msg": human_msg,
                "assistant_text": assistant_text,
            })
    return units


def _units_to_conversations(units: list[dict]) -> list[dict]:
    """
    Baut aus einer Liste flacher Paar-Units wieder Konversations-Objekte im
    Export-Format - gruppiert nach aufeinanderfolgenden Paaren derselben
    Ursprungskonversation, damit eine Konversation, die komplett in einen
    Chunk passt, dort auch als eine zusammenhaengende Konversation erhalten bleibt.
    """
    conversations = []
    current_uuid = object()  # Sentinel, das nie einer echten uuid entspricht
    current_conv = None

    for unit in units:
        if unit["conv"]["uuid"] != current_uuid:
            current_uuid = unit["conv"]["uuid"]
            current_conv = {
                "uuid": current_uuid,
                "name": unit["conv"]["name"],
                "chat_messages": [],
            }
            conversations.append(current_conv)
        current_conv["chat_messages"].append(unit["human_msg"])
        current_conv["chat_messages"].append({
            "sender": "assistant",
            "text": unit["assistant_text"],
        })

    return conversations


def split_export(export_path: Path, max_pairs: int, out_dir: Path) -> list[Path]:
    data = json.loads(export_path.read_text(encoding="utf-8"))
    conversations = data if isinstance(data, list) else [data]

    units = _flatten_pairs(conversations)
    out_dir.mkdir(parents=True, exist_ok=True)

    written = []
    for chunk_index, start in enumerate(range(0, len(units), max_pairs), start=1):
        chunk_units = units[start:start + max_pairs]
        chunk_conversations = _units_to_conversations(chunk_units)
        out_path = out_dir / f"conversations-chunk-{chunk_index:02d}.json"
        out_path.write_text(
            json.dumps(chunk_conversations, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        written.append(out_path)
        n_convs = len({u["conv"]["uuid"] for u in chunk_units})
        print(f"{out_path.name}: {len(chunk_units)} Paare aus {n_convs} Konversation(en)")

    return written


def main():
    parser = argparse.ArgumentParser(description="Claude.ai-Export in kleinere Haeppchen aufteilen")
    parser.add_argument("export_path", type=Path, help="Pfad zur conversations.json")
    parser.add_argument("--max-pairs", type=int, default=20, help="Max. Frage/Antwort-Paare pro Chunk (Default: 20)")
    parser.add_argument("--out-dir", type=Path, default=None, help="Zielordner (Default: 'chunks' neben der Export-Datei)")
    args = parser.parse_args()

    if not args.export_path.exists():
        print(f"Datei nicht gefunden: {args.export_path}")
        return

    out_dir = args.out_dir or args.export_path.parent / "chunks"
    written = split_export(args.export_path, args.max_pairs, out_dir)
    print(f"\n{len(written)} Chunk-Dateien geschrieben nach {out_dir}")


if __name__ == "__main__":
    main()
