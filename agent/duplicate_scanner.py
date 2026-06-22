"""
duplicate_scanner.py
---------------------
Hybrid-Duplikat-Scanner fuer das persoenliche Second Brain.

Zwei Stufen:
  1. Textbasierter Vorfilter (difflib, kostenlos, schnell)
     Vergleicht Titel und Kurzfassung aller Wiki-Seiten paarweise.
     Paare mit Aehnlichkeit < THRESHOLD_TEXT werden sofort ausgeschieden.

  2. LLM-Bewertung (OpenRouter/Mistral, nur fuer Grenzfaelle)
     Paare im Bereich THRESHOLD_TEXT..THRESHOLD_CLEAR werden dem LLM
     vorgelegt. Paare ueber THRESHOLD_CLEAR gelten direkt als Duplikat.

Ergebnisse landen in der duplicate_candidates Tabelle und werden
im Dashboard unter dem Tab 'Duplikate' angezeigt.

Aufruf: POST /duplicates/scan  (manuell ueber das Webinterface)
"""

import sys
import re
from pathlib import Path
from difflib import SequenceMatcher

import markdown

sys.path.append(str(Path(__file__).parent.parent / "backend"))
sys.path.append(str(Path(__file__).parent))
import database  # noqa: E402

WIKI_DIR = Path(__file__).parent.parent / "data" / "wiki"

# Schwellenwerte fuer den Hybrid-Ansatz
THRESHOLD_TEXT = 0.35    # Unter diesem Wert: sofort aussortieren (kein LLM-Call)
THRESHOLD_CLEAR = 0.80   # Ueber diesem Wert: sofort als Duplikat markieren (kein LLM noetig)
# Dazwischen (0.35 - 0.80): LLM entscheidet


def _extract_meta_and_text(path: Path) -> dict:
    """Liest eine Wiki-Seite und extrahiert Titel, Kurzfassung und Rohtext."""
    raw = path.read_text(encoding="utf-8")

    # Front-Matter entfernen fuer den Textvergleich
    content = re.sub(r"^---.*?---\s*", "", raw, flags=re.DOTALL)

    # Titel (erste H1-Zeile)
    title_match = re.search(r"^#\s+(.+)$", content, re.MULTILINE)
    title = title_match.group(1).strip() if title_match else path.stem

    # Kurzfassung (Abschnitt "## Kurzfassung" oder erste 300 Zeichen)
    summary_match = re.search(
        r"##\s+Kurzfassung\s*\n(.*?)(?=\n##|\Z)", content, re.DOTALL
    )
    summary = summary_match.group(1).strip()[:300] if summary_match else content[:300]

    return {
        "slug":    path.stem,
        "title":   title,
        "summary": summary,
        "text":    f"{title} {summary}",  # kombiniert fuer Textvergleich
    }


def _text_similarity(a: str, b: str) -> float:
    """Gibt einen Aehnlichkeitswert 0..1 zurueck (difflib SequenceMatcher)."""
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()


def _llm_similarity(page_a: dict, page_b: dict) -> float:
    """
    Laedt das LLM ob zwei Seiten inhaltlich dasselbe Konzept beschreiben.
    Gibt einen Wert 0..1 zurueck (0 = komplett verschieden, 1 = identisch).
    Nutzt den aktuell konfigurierten Provider aus llm_provider.py.
    """
    from llm_provider import call_llm, LLMCallError

    prompt = f"""Bewerte ob diese zwei Wiki-Seiten dasselbe Konzept beschreiben.

Seite A: "{page_a['title']}"
{page_a['summary']}

Seite B: "{page_b['title']}"
{page_b['summary']}

Antworte NUR mit einer Zahl zwischen 0 und 1:
- 0.0 = komplett unterschiedliche Konzepte
- 0.5 = verwandt aber eigenstaendig
- 1.0 = dasselbe Konzept, sollte zusammengefuehrt werden

Zahl:"""

    try:
        result = call_llm(
            messages=[{"role": "user", "content": prompt}],
            tools_openai_format=[]
        )
        raw = result["choices"][0]["message"]["content"].strip()
        # Erste Zahl im Text extrahieren (Modell schreibt manchmal mehr als nur die Zahl)
        match = re.search(r"(0?\.\d+|[01]\.?\d*)", raw)
        if match:
            val = float(match.group(1))
            return min(max(val, 0.0), 1.0)
    except (LLMCallError, KeyError, ValueError):
        pass
    # Fallback: Textaehnlichkeit nochmal verwenden wenn LLM nicht antwortet
    return _text_similarity(page_a["text"], page_b["text"])


def run_scan() -> dict:
    """
    Fuehrt einen vollstaendigen Duplikat-Scan durch.
    Gibt ein Ergebnis-Dict zurueck mit:
      pages_scanned, candidates_found, details (Liste der Kandidaten)
    """
    pages = [_extract_meta_and_text(p) for p in sorted(WIKI_DIR.glob("*.md"))]
    n = len(pages)

    if n < 2:
        database.log_scan(n, 0)
        return {"pages_scanned": n, "candidates_found": 0, "details": []}

    candidates = []
    llm_calls = 0

    # Paarweiser Vergleich aller Wiki-Seiten
    for i in range(n):
        for j in range(i + 1, n):
            a, b = pages[i], pages[j]

            # Stufe 1: Textvergleich
            text_sim = _text_similarity(a["text"], b["text"])

            if text_sim < THRESHOLD_TEXT:
                # Zu unterschiedlich – kein LLM-Call noetig
                continue

            if text_sim >= THRESHOLD_CLEAR:
                # Eindeutig aehnlich – kein LLM-Call noetig
                llm_sim = None
                final_sim = text_sim
            else:
                # Grenzfall – LLM entscheiden lassen
                llm_sim = _llm_similarity(a, b)
                final_sim = llm_sim
                llm_calls += 1

            # Nur speichern wenn finale Aehnlichkeit relevant
            if final_sim >= THRESHOLD_TEXT:
                entry_id = database.upsert_duplicate_candidate(
                    a["slug"], b["slug"], text_sim, llm_sim
                )
                candidates.append({
                    "id":             entry_id,
                    "slug_a":         a["slug"],
                    "slug_b":         b["slug"],
                    "title_a":        a["title"],
                    "title_b":        b["title"],
                    "similarity_text": round(text_sim, 2),
                    "similarity_llm":  round(llm_sim, 2) if llm_sim else None,
                    "final":          round(final_sim, 2),
                })

    database.log_scan(n, len(candidates))
    print(f"[Scanner] {n} Seiten geprüft, {len(candidates)} Kandidaten, {llm_calls} LLM-Calls")
    return {
        "pages_scanned":    n,
        "candidates_found": len(candidates),
        "llm_calls":        llm_calls,
        "details":          sorted(candidates, key=lambda x: -x["final"]),
    }


def merge_pages(slug_a: str, slug_b: str, candidate_id: str) -> dict:
    """
    Fuehrt zwei Wiki-Seiten per LLM zusammen.
    - Erstellt eine neue, vereinte Seite
    - Markiert beide Originalseiten als 'veraltet'
    - Gibt die neue Wiki-Seite als Dict zurueck
    """
    from llm_provider import call_llm, LLMCallError

    path_a = WIKI_DIR / f"{slug_a}.md"
    path_b = WIKI_DIR / f"{slug_b}.md"

    if not path_a.exists() or not path_b.exists():
        return {"status": "error", "error": "Eine oder beide Seiten nicht gefunden"}

    content_a = path_a.read_text(encoding="utf-8")
    content_b = path_b.read_text(encoding="utf-8")

    from datetime import datetime
    today = datetime.now().strftime("%Y-%m-%d")

    prompt = f"""Du bist der Wiki-Maintainer fuer ein persoenliches Second Brain.
Fuehre diese zwei Wiki-Seiten zu einer einzigen, optimalen Seite zusammen.

=== SEITE A ({slug_a}) ===
{content_a}

=== SEITE B ({slug_b}) ===
{content_b}

Regeln:
- Behalte den besten/praegnantesten Titel
- Verwende als Slug den praenangnantesten der beiden Slugs (oder einen neuen besseren)
- Fuehre Kurzfassung und Details zusammen (kein Inhalt verlieren)
- Kombiniere alle Quellen aus beiden 'quelle:'-Feldern
- Behalte alle Verlinkungen aus 'verknuepft_mit' beider Seiten
- Setze 'letzte_aktualisierung: {today}'
- Setze 'status: stabil'
- Schreibe die Seite im exakten Wiki-Format mit Front-Matter

Antworte NUR mit dem vollstaendigen Markdown-Inhalt der neuen Seite, nichts sonst."""

    try:
        result = call_llm(
            messages=[{"role": "user", "content": prompt}],
            tools_openai_format=[]
        )
        merged_content = result["choices"][0]["message"]["content"].strip()
    except (LLMCallError, KeyError) as e:
        return {"status": "error", "error": str(e)}

    # Neuen Slug aus dem Front-Matter extrahieren
    slug_match = re.search(r"konzept:\s*([a-z0-9\-]+)", merged_content)
    new_slug = slug_match.group(1) if slug_match else f"{slug_a}-merged"

    # Neue Seite schreiben
    new_path = WIKI_DIR / f"{new_slug}.md"
    new_path.write_text(merged_content, encoding="utf-8")

    # Originalseiten als veraltet markieren
    for slug, path in [(slug_a, path_a), (slug_b, path_b)]:
        old_content = path.read_text(encoding="utf-8")
        # Status auf 'veraltet' setzen und Verweis ergänzen
        updated = re.sub(r"status:\s*\w+", f"status: veraltet", old_content)
        if "zusammengefuehrt_in:" not in updated:
            updated = updated.replace(
                f"status: veraltet",
                f"status: veraltet\nzusammengefuehrt_in: {new_slug}"
            )
        path.write_text(updated, encoding="utf-8")

    # Datenbank aktualisieren
    database.update_duplicate_status(candidate_id, "merged")

    return {
        "status":      "ok",
        "new_slug":    new_slug,
        "new_content": merged_content,
    }
