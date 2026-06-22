```markdown
---
konzept: rag-uebersicht
quelle: 20260618-110615.md, 20260618-111521.md, 20260618-112056.md
letzte_aktualisierung: 2026-06-22
status: stabil
verknuepft_mit: [llm_wiki_vs_rag, secondbrain_kaparthy, llm-wiki-konzept, wissensmanagement, neurosymbolische-systeme, karpathy-second-brain, wissensmanagement-und-erp]
---

# Retrieval Augmented Generation (RAG)

## Kurzfassung
Retrieval Augmented Generation (RAG) kombiniert ein Large Language Model (LLM) mit einer externen Such- und Abruffunktion, um bei Anfragen relevante Dokumente aus einer durchsuchbaren Wissensbasis (z.B. Vektordatenbank oder Knowledge Graph) abzurufen. Dadurch wird die Verlässlichkeit der Antworten erhöht, Kontexttiefe geschaffen und Halluzinationen reduziert. Das Wissen bleibt außerhalb des LLMs gespeichert und wird bei Bedarf dynamisch abgerufen.

## Details

### Funktionsweise
Der RAG-Prozess umfasst folgende Schritte:

1. **Ingestion** – Dokumente werden in Chunks (meist 256–1024 Token) zerlegt, um sie verarbeitbar zu machen.
2. **Embedding** – Jeder Chunk wird durch ein Embedding-Modell in einen Vektorraum überführt, der semantische Ähnlichkeiten abbildet.
3. **Storage** – Die Vektoren werden in einer Vector-DB (z.B. Pinecone, Weaviate, Chroma, pgvector) gespeichert.
4. **Query** – Die Nutzereingabe wird ebenfalls embedded und die ähnlichsten Vektoren werden gesucht.
5. **Injection** – Die gefundenen Chunks werden dem LLM als Kontext im Prompt mitgegeben.
6. **Generation** – Das LLM erzeugt die Antwort ausschließlich auf Basis des abgerufenen Kontexts.

### Vorteile
- **Skalierbarkeit**: Funktioniert auch bei Millionen von Dokumenten, da nicht alles im Kontextfenster des Modells passen muss.
- **Echtzeit-Updates**: Der Index kann inkrementell aktualisiert werden, ohne das LLM zu ändern.
- **Quellenangaben**: Präzise Zitierfähigkeit, da bekannt ist, welcher Chunk verwendet wurde.
- **Long-Tail-Abdeckung**: Ermöglicht Abfrage von spezifischen, vorher nicht antizipierbaren Informationen.

### Nachteile & Fallstricke
- **Chunking-Probleme**: Falsche Teilung zerstört Sinnzusammenhänge (z.B. isolierte Zahlenangaben ohne Kontext).
- **Retrieval-Fehler**: Vektorähnlichkeit ≠ semantische Relevanz → falsche oder fehlende Treffer.
- **Latenz & Kosten**: Embedding-Calls und Vektor-Suchen erhöhen die Rechenlast und Kosten.
- **Infrastruktur-Komplexität**: Benötigt Embedding-Pipeline, Vector-DB, Chunking-Logik und Tuning.
- **Stale Index**: Veraltete Daten führen zu falschen Antworten, wenn der Index nicht aktuell gehalten wird.

### Anwendungsfälle
RAG ist besonders sinnvoll bei:
- **Großen Wissensbasen** (>50.000–100.000 Token), die nicht im Kontextfenster des Modells passen.
- **Dynamischen Inhalten** (News, Lagerbestände, Live-Daten), die regelmäßig aktualisiert werden müssen.
- **Quellenangaben** (rechtlich, wissenschaftlich oder unternehmensintern).
- **Multi-Domänen-Systemen**, die über verschiedene Bereiche (HR, Finance, IT etc.) hinweg relevante Treffer liefern sollen.

### Alternativen & Ergänzungen
- **Fine-Tuning**: Kann Stil oder Antwortformate anpassen, ersetzt aber kein faktisches Wissen.
- **Hybridansatz**: LLM-Wiki für stabilen Kern + RAG für dynamische/umfangreiche Inhalte.
- **Parameter-Efficient Fine-Tuning (LoRA/QLoRA)**: Ergänzt RAG für spezifische Antwortstile.

### Offene Design-Fragen
Noch ungeklärt ist die optimale Kombination von RAG und LLM-Wiki bei großen Dokumentenbeständen mit unklarer Nutzwertverteilung. Zudem bleibt die Frage offen, wie mit laufenden Dokumentenänderungen umgegangen wird und wie die Interaktion mit dem LLM-Wiki gestaltet sein sollte (z.B. über RAG oder MCP-Schnittstelle). → Siehe offene Frage: `rag-llm-wiki-kombination-und-interaktion`
```