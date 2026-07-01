---
konzept: rag_overview
quelle: 20260618-110615.md
letzte_aktualisierung: 2026-06-18
status: veraltet
zusammengefuehrt_in: rag-uebersicht
verknuepft_mit: [llm_wiki_vs_rag, secondbrain_kaparthy]
---

# Retrieval Augmented Generation (RAG)

## Kurzfassung
RAG kombiniert ein LLM mit einer externen Suche, um relevante Dokumente bei Anfragen abzurufen, wodurch Verlässlichkeit und Kontext‑Tiefe erhöht werden.

## Details
Der Prozess umfasst Ingestion (Chunking), Embedding, Vektordatenbank‑Speicherung, Query‑Embedding, Retrieval und Injektion des gefundenen Textes in das LLM‑Prompt. Vorteile: Skalierbarkeit für große Wissensbasen, Echtzeit‑Updates, native Quell‑Zitationen. Nachteile: Infrastruktur‑Komplexität, Chunk‑Probleme, mögliche Retrieval‑Fehler und zusätzliche Latenz.

## Verwandte Gedanken
- Siehe [[llm_wiki_vs_rag]] für den Gegenvergleich.
- Siehe [[secondbrain_kaparthy]] für ein System, das RAG bewusst vermeidet.
