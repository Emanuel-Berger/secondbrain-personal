---
konzept: llm-wiki
quelle: [20260618-110101.md, 20260618-111521.md]
letzte_aktualisierung: 2026-06-20
status: stabil
verknuepft_mit: [rag, karpathy-second-brain, llm-wiki-vs-rag, second-brain-claude, rag-llm-wiki-integration]
---

# LLM Wiki Konzept

## Kurzfassung
Ein LLM Wiki ist eine kompakte, strukturierte Markdown-Wissensbasis, die direkt im Kontextfenster des LLM platziert wird. Es ersetzt bei kleinen bis mittleren Datenmengen die komplexe RAG-Infrastruktur durch eine kuratierte "Living Document"-Struktur.

## Details
Anstatt Informationen dynamisch abzurufen, wird das gesamte relevante Wissen als hochverdichteter Text an das Modell übergeben.

### Eigenschaften eines guten LLM Wikis
- **Kompaktheit:** Keine Redundanz, jedes Wort zählt (reduziert Token-Kosten).
- **Struktur:** Klare Hierarchien und Definitionen, optimiert für die maschinelle Verarbeitung.
- **Kuratierung:** Aktives Pflegen von Fakten und Beziehungen statt einem "Daten-Dump".

### Vergleich zu RAG
- **Zuverlässigkeit:** 100% Abdeckung des Inhalts (keine Retrieval-Fehler), solange es in das Kontextfenster passt.
- **Komplexität:** Sehr gering (nur Markdown-Dateien), keine Vektordatenbanken oder Embedding-Pipelines nötig.
- **Limitierung:** Begrenzt durch die maximale Kontextlänge des Modells (z.B. 200k bei Claude 3.5).

## Verwandte Gedanken
- [[rag]] für großskalige Datenmengen.
- [[karpathy-second-brain]] als konkrete Implementierung dieses Ansatzes.
