```markdown
---
konzept: rag
quelle: [20260618-110615.md, 20260618-111521.md]
letzte_aktualisierung: 2026-06-22
status: veraltet
zusammengefuehrt_in: rag
verknuepft_mit: [llm-wiki, wissensmanagement, llm_wiki_vs_rag, secondbrain_kaparthy]
---

# Retrieval Augmented Generation (RAG)

## Kurzfassung
RAG (Retrieval Augmented Generation) ist ein Verfahren, das Large Language Models (LLMs) durch den dynamischen Abruf externer, spezifischer Wissensquellen ergänzt, um die **Verlässlichkeit** der Antworten zu erhöhen, **Halluzinationen** zu reduzieren und **kontextuelle Tiefe** zu ermöglichen. Es ermöglicht den Zugriff auf aktuelle oder interne Daten ohne aufwendiges Fine-Tuning, indem es die Wissensquelle vom Modell trennt und relevante Textabschnitte aus einer Datenbank in den Prompt integriert.

## Details
RAG funktioniert durch eine **drei-phasige Pipeline**:
1. **Ingestion & Embedding**: Dokumente werden in semantisch sinnvolle Chunks unterteilt und als **Vektoren** (Embeddings) in einer Datenbank gespeichert.
2. **Retrieval**: Bei einer Anfrage wird die Query ebenfalls in ein Embedding umgewandelt und durch eine **semantische Vektorsuche** oder **fuzzy Keyword-Suche** nach passenden Passagen gesucht.
3. **Generation**: Die gefundenen Textabschnitte werden dem LLM als Kontext bereitgestellt, das diese nutzt, um die Antwort zu generieren.

### Kernprozess (vertieft)
- **Chunking**: Dokumente werden in überschaubare Abschnitte zerlegt (z. B. nach Absätzen oder Metadaten), um Kontextverlust zu minimieren.
- **Vektordatenbank**: Speichert die Embeddings und ermöglicht schnelle, semantische Abfragen (z. B. mit FAISS, Pinecone oder Weaviate).
- **Query-Embedding**: Die Nutzeranfrage wird ebenfalls in ein Vektorformat umgewandelt, um eine präzise Suche zu ermöglichen.
- **Prompt-Injektion**: Die relevanten Chunks werden dem LLM-Prompt hinzugefügt, sodass es sie bei der Antwortverarbeitung berücksichtigen kann.

### Vor- und Nachteile
| **Vorteile**                          | **Nachteile**                          |
|---------------------------------------|----------------------------------------|
| ✅ **Skalierbarkeit**: Verarbeitung von Millionen Dokumenten | ❌ **Infrastrukturaufwand**: Benötigt Vektordatenbanken und Embedding-Modelle |
| ✅ **Echtzeit-Updates**: Wissensbasis kann dynamisch aktualisiert werden | ❌ **Retrieval-Risiken**: Falsche oder unvollständige Chunks ("Retrieval Misses") |
| ✅ **Quellenattribution**: Native Zitierfähigkeit der verwendeten Dokumente | ❌ **Chunking-Probleme**: Granularität beeinflusst Kontextgenauigkeit |
| ✅ **Kein Fine-Tuning nötig**: Flexible Anpassung an neue Daten | ❌ **Latenz**: Abhängig von der Retrieval-Geschwindigkeit |

## Verwandte Konzepte & Alternativen
- **[LLM-Wiki](llm-wiki)**: Effizientere Alternative für **kleinere Wissensbasen**, da es auf statische, optimierte Datenstrukturen setzt.
- **[Wissensmanagement](wissensmanagement)**: Strategische Steuerung der Datenquellen, um RAG-Systeme nachhaltig zu betreiben.
- **[LLM-Wiki vs. RAG](llm_wiki_vs_rag)**: Gegenüberstellung der beiden Ansätze mit Fokus auf Use-Cases und Performance.
- **[SecondBrain (Kaparthy)](secondbrain_kaparthy)**: System, das RAG bewusst vermeidet und stattdessen auf **manuelle Wissensorganisation** setzt.
```