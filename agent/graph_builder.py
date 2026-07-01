"""
graph_builder.py
-----------------
Baut den Wissensgraphen aus drei Quellen:

  1. Wiki-Seiten       (data/wiki/*.md)     → Knoten Typ 'wiki'
  2. Rohnotizen        (data/raw/*.md)      → Knoten Typ 'raw'
  3. Offene Fragen     (optimizations DB)   → Knoten Typ 'question'

Kanten:
  raw      -[GESCHRIEBEN_ZU]->  wiki      (via quelle:-Feld im Front-Matter)
  wiki     -[VERKNUEPFT_MIT]->  wiki      (via verknuepft_mit:-Feld)
  question -[BEANTWORTET_IN]->  wiki      (wenn status=resolved + answer_source)
  question -[OFFEN_ZU]->       wiki       (wenn topic eines Wiki-Konzepts ähnelt)

Wird von /graph/data aufgerufen und gibt ein dict mit nodes + edges zurück
das direkt von D3.js verarbeitet werden kann.
"""

import re
import sys
from pathlib import Path

import markdown as md_lib

sys.path.append(str(Path(__file__).parent.parent / "backend"))

BASE_DIR  = Path(__file__).parent.parent / "data"
RAW_DIR   = BASE_DIR / "raw"
WIKI_DIR  = BASE_DIR / "wiki"

# Farben pro Knoten-Typ
COLORS = {
    "wiki":     "#2563eb",   # blau
    "raw":      "#16a34a",   # grün
    "question": "#dc2626",   # rot (offen)
    "resolved": "#9ca3af",   # grau (beantwortet)
}


def _parse_frontmatter(path: Path) -> dict:
    """Liest YAML-Front-Matter aus einer Markdown-Datei."""
    raw = path.read_text(encoding="utf-8")
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n", raw, re.DOTALL)
    if not match:
        return {}
    fm = {}
    for line in match.group(1).splitlines():
        if ":" in line:
            key, _, val = line.partition(":")
            fm[key.strip()] = val.strip()
    return fm


def _parse_list_field(value: str) -> list[str]:
    """Parst 'verknuepft_mit: [a, b, c]' zu ['a', 'b', 'c']."""
    value = value.strip("[] ")
    if not value:
        return []
    return [s.strip() for s in value.split(",") if s.strip()]


def _parse_source_list(value: str) -> list[str]:
    """
    Parst das quelle:-Feld das entweder ein einzelner Pfad oder
    eine kommaseparierte Liste sein kann.
    Extrahiert den Dateinamen ohne Verzeichnis und Extension.
    """
    parts = [p.strip() for p in value.split(",") if p.strip()]
    slugs = []
    for p in parts:
        # "data/raw/20260618-102129.md" → "20260618-102129"
        name = Path(p).stem
        if name:
            slugs.append(name)
    return slugs


def _first_line(path: Path) -> str:
    """Liest die erste nicht-leere Zeile einer Datei als Vorschau."""
    try:
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip().lstrip("#").strip()
            if line and not line.startswith("---"):
                return line[:80]
    except Exception:
        pass
    return path.stem


def build_graph() -> dict:
    """
    Hauptfunktion: baut den vollständigen Graphen und gibt
    {'nodes': [...], 'edges': [...]} zurück.
    """
    import database
    database.init_db()

    nodes = []
    edges = []
    seen_edges: set[tuple] = set()
    node_ids:  set[str]   = set()

    def add_node(node_id: str, **kwargs):
        if node_id not in node_ids:
            nodes.append({"id": node_id, **kwargs})
            node_ids.add(node_id)

    def add_edge(source: str, target: str, relation: str):
        key = (source, target, relation)
        if key not in seen_edges and source in node_ids and target in node_ids:
            seen_edges.add(key)
            edges.append({"source": source, "target": target, "relation": relation})

    # ── 1. Wiki-Seiten ────────────────────────────────────────────────────────
    wiki_sources: dict[str, list[str]] = {}   # slug → [raw-slugs]
    wiki_links:   dict[str, list[str]] = {}   # slug → [linked-slugs]

    for path in sorted(WIKI_DIR.glob("*.md")):
        fm     = _parse_frontmatter(path)
        slug   = path.stem
        status = fm.get("status", "unbekannt")

        if status == "veraltet":
            continue   # veraltete Seiten nicht im Graphen

        add_node(
            slug,
            label=slug.replace("-", " "),
            type="wiki",
            status=status,
            color=COLORS["wiki"],
            preview=_first_line(path),
            url=f"/wiki/{slug}",
        )

        # Quellen für spätere Kanten merken
        quelle = fm.get("quelle", "")
        if quelle:
            wiki_sources[slug] = _parse_source_list(quelle)

        # Verlinkungen merken
        linked = _parse_list_field(fm.get("verknuepft_mit", ""))
        if linked:
            wiki_links[slug] = linked

    # ── 2. Rohnotizen ─────────────────────────────────────────────────────────
    for path in sorted(RAW_DIR.glob("*.md")):
        if path.name == ".gitkeep":
            continue
        slug = path.stem
        add_node(
            slug,
            label=slug,           # Zeitstempel als Label
            type="raw",
            color=COLORS["raw"],
            preview=_first_line(path),
            url=None,
        )

    # ── 3. Offene Fragen ──────────────────────────────────────────────────────
    all_questions = database.get_all_questions_by_status()
    all_q = (
        all_questions.get("pending",  []) +
        all_questions.get("checked",  []) +
        all_questions.get("resolved", [])
    )

    for q in all_q:
        q_id    = f"question-{q['id'][:8]}"
        status  = q.get("status", "pending")
        is_resolved = status == "resolved"

        add_node(
            q_id,
            label=(q.get("topic") or "Frage")[:40],
            type="question",
            status=status,
            color=COLORS["resolved"] if is_resolved else COLORS["question"],
            preview=q.get("description", "")[:80],
            url="/gaps",
        )

    # ── Kanten Wiki ↔ Wiki ────────────────────────────────────────────────────
    for slug, linked in wiki_links.items():
        for target in linked:
            if slug in node_ids and target in node_ids:
                key = tuple(sorted([slug, target]))
                if key not in seen_edges:
                    seen_edges.add(key)
                    edges.append({
                        "source":   slug,
                        "target":   target,
                        "relation": "VERKNUEPFT_MIT",
                    })

    # ── Kanten Raw → Wiki ─────────────────────────────────────────────────────
    for wiki_slug, raw_slugs in wiki_sources.items():
        for raw_slug in raw_slugs:
            if raw_slug in node_ids and wiki_slug in node_ids:
                add_edge(raw_slug, wiki_slug, "GESCHRIEBEN_ZU")

    # ── Kanten Fragen → Wiki ──────────────────────────────────────────────────
    for q in all_q:
        q_id   = f"question-{q['id'][:8]}"
        status = q.get("status", "pending")

        if status == "resolved" and q.get("answer_source"):
            # Beantwortete Frage → Wiki-Seite die die Antwort enthält
            answer_wiki = Path(q["answer_source"]).stem  # "wiki/rag-architektur" → "rag-architektur"
            if answer_wiki in node_ids and q_id in node_ids:
                add_edge(q_id, answer_wiki, "BEANTWORTET_IN")

    return {"nodes": nodes, "edges": edges}
