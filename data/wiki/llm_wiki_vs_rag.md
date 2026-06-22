---
konzept: llm_wiki_vs_rag
quelle: 20260618-111521.md
letzte_aktualisierung: 2026-06-18
status: stabil
verknuepft_mit: [secondbrain_kaparthy, rag_overview]
---

# LLM Wiki vs. Retrieval Augmented Generation

## Kurzfassung
Ein LLM‑Wiki ist ein kompakter, strukturierter Markdown‑Wissensbestand, der komplett im Kontextfenster eines LLMs geladen wird, während RAG externe Dokumente via Vektor‑Suche einbindet. Wikis sind simpel und zuverlässig für kleine Wissensbasen; RAG skaliert für große, dynamische Daten.

## Details
Der Vergleich umfasst Setup‑Komplexität, Infrastruktur, Token‑Kosten, Zuverlässigkeit, Aktualisierungs‑Workflow und Anwendungs‑Szenarien. Kernpunkte: LLM‑Wiki reduziert Token‑Verbrauch um bis zu 95 % gegenüber unstrukturierter Dokumenten‑Einspeisung, benötigt keine Vektor‑Datenbank und bietet feste Kontext‑Verfügbarkeit. RAG ist nötig, wenn die Wissensbasis > 50 k‑Tokens, häufige Echtzeit‑Updates oder detaillierte Quell‑Zitationen gefordert sind.

## Verwandte Gedanken
- Siehe [[secondbrain_kaparthy]] für das zugrunde liegende System.
- Siehe [[rag_overview]] für einen Überblick über Retrieval‑Augmented Generation.
