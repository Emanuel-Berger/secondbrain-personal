---
konzept: secondbrain_kaparthy
quelle: 20260618-105835.md, 20260618-110101.md
letzte_aktualisierung: 2026-06-18
status: veraltet
zusammengefuehrt_in: karpathy-second-brain
verknuepft_mit: [llm_wiki_vs_rag, ragn_overview, claude_code]
---

# SecondBrain nach Karpathy

## Kurzfassung
Ein selbstaktualisierendes, mitdenkendes System, das Rohdaten in `/raw` sammelt und strukturierte Wiki‑Seiten in `/wiki` erzeugt, um LLM‑Prompt‑Kontexte zu füllen.

## Details
Der Ansatz trennt unstrukturierte Notizen (Artikel, Transkripte, PDFs) von kondensiertem Wissen. Ein Agent durchsucht `data/raw/`, destilliert Inhalte in markdown‑basierten Konzept‑Pages und verknüpft diese gegenseitig. Die Idee stammt von Andrej Karpathy und wird mit Claude Code umgesetzt. Ziel ist, Token‑Verbrauch zu minimieren und zuverlässige Kontext‑Informationen bereitzustellen, ohne eine RAG‑Pipeline zu benötigen.

## Verwandte Gedanken
- Siehe [[llm_wiki_vs_rag]] für den Vergleich mit Retrieval‑Augmented Generation.
- Siehe [[claude_code]] für die technische Umsetzung.
