---
konzept: llm-wiki-konzept
quelle: 20260618-110101.md, 20260618-111521.md
letzte_aktualisierung: 2024-06-18
status: stabil
verknuepft_mit: [retrieval-augmented-generation, wissensmanagement, llm-wiki-vs-rag, karpathy-second-brain, kaparthy-second-brain, second-brain-principles, rag-overview, rag-llm-wiki-integration, neurosymbolische-systeme, wissensmanagement-und-erp, ki-und-fuehrung, narm-methodik]
---

# LLM-Wiki Konzept

## Kurzfassung
Ein LLM-Wiki ist eine strukturierte Markdown-Wissensbasis, die speziell für die Verarbeitung durch Language Models optimiert ist. Im Gegensatz zu traditionellen RAG-Systemen wird das gesamte Wissen direkt in den Kontext-Fenster geladen, wodurch Token-Verbrauch um bis zu 95% reduziert und Systemkomplexität minimiert wird.

## Details
Das LLM-Wiki nach Andrej Karpathy basiert auf der Trennung von Rohdaten und strukturierten Wiki-Seiten. Die Bausteine sind:
- `raw/` - rohe, zeitgestempelte Notizen
- `wiki/` - destillierte Wissensseiten
- `agents.md` - Regeln für KI-Agenten
- `log.md` - Operations-Protokoll
- `index.md` - Inhaltsverzeichnis

### Eigenschaften eines guten LLM-Wiki:
- Prägnant aber vollständig - jedes Wort hat seinen Platz
- Gut strukturiert mit klaren Überschriften und Formatierung
- Faktenbasiert mit konkreten Definitionen und Beispielen
- Kuratiert - Absichtliche Auswahl relevanter Inhalte
- Wartbar - wächst wie ein lebendiges Dokument

## Verwandte Gedanken
- [[retrieval-augmented-generation]]
- [[wissensmanagement]]