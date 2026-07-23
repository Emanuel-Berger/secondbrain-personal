"""
load_pages.py
--------------
Laedt alle Wiki-Seiten mit status: stabil aus data/wiki/*.md.

Bewusst eigenstaendig: kein Import aus backend/ oder agent/, nur direktes
Parsen der Markdown-Dateien - dieses Experiment soll unabhaengig von der
Haupt-App laufen.
"""

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
WIKI_DIR = REPO_ROOT / "data" / "wiki"


def _parse_frontmatter(raw: str) -> dict:
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n", raw, re.DOTALL)
    if not match:
        return {}
    fm = {}
    for line in match.group(1).splitlines():
        if ":" in line:
            key, _, val = line.partition(":")
            fm[key.strip()] = val.strip()
    return fm


def _section(content: str, heading: str) -> str:
    """Extrahiert den Text unter einer '## <heading>'-Markdown-Sektion."""
    match = re.search(rf"##\s+{heading}\s*\n(.*?)(?=\n##|\Z)", content, re.DOTALL)
    return match.group(1).strip() if match else ""


def load_stable_pages() -> list[dict]:
    """
    Gibt alle Wiki-Seiten mit status: stabil zurueck, je als Dict mit:
      slug, title, kurzfassung, details, quelle, verknuepft_mit (Liste)
    """
    pages = []
    for path in sorted(WIKI_DIR.glob("*.md")):
        raw = path.read_text(encoding="utf-8")
        fm = _parse_frontmatter(raw)
        if fm.get("status") != "stabil":
            continue

        content = re.sub(r"^---.*?---\s*", "", raw, flags=re.DOTALL)
        title_match = re.search(r"^#\s+(.+)$", content, re.MULTILINE)
        title = title_match.group(1).strip() if title_match else path.stem

        linked_raw = fm.get("verknuepft_mit", "").strip("[] ")
        linked = [s.strip() for s in linked_raw.split(",") if s.strip()]

        pages.append({
            "slug":           path.stem,
            "title":          title,
            "kurzfassung":    _section(content, "Kurzfassung"),
            "details":        _section(content, "Details"),
            "quelle":         fm.get("quelle", ""),
            "verknuepft_mit": linked,
        })
    return pages


if __name__ == "__main__":
    for p in load_stable_pages():
        print(f"- {p['slug']}: {p['kurzfassung'][:80]}")
