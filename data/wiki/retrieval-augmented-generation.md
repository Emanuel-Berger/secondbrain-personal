---
konzept: retrieval-augmented-generation
quelle: 20260618-110615.md, 20260618-111521.md, 20260618-112056.md
letzte_aktualisierung: 2026-06-20
status: veraltet
zusammengefuehrt_in: rag-uebersicht
verknuepft_mit: [llm-wiki-konzept, llm-wiki-vs-rag, wissensmanagement, neurosymbolische-systeme, karpathy-second-brain, wissensmanagement-und-erp]
---

# Retrieval Augmented Generation (RAG)

## Kurzfassung
RAG kombiniert ein Large Language Model mit einer externen Such‑ und Abruffunktion, um aktuelle Dokumente als Kontext zu liefern und Halluzinationen zu reduzieren. Das Wissen bleibt außerhalb des LLMs in einer durchsuchbaren Quelle (Vektordatenbank, Knowledge Graph etc.) und wird bei Bedarf abgerufen.

## Details
### Wie RAG funktioniert
1. **Ingestion** – Dokumente werden in Chunks (256‑1024 Token) zerlegt.
2. **Embedding** – Jeder Chunk wird durch ein Embedding-Modell in einen Vektor überführt.
3. **Storage** – Die Vektoren werden in einer Vector-DB (Pinecone, Weaviate, Chroma, pgvector…) abgelegt.
4. **Query** – Die Nutzereingabe wird ebenfalls embedded und die nächsten Vektoren gesucht.
5. **Injection** – Die gefundenen Chunks werden zusammen mit dem Prompt an das LLM übergeben.
6. **Generation** – Das LLM erzeugt die Antwort ausschließlich aus dem abgerufenen Kontext.

### Vorteile
* Skaliert auf Millionen von Dokumenten – das gesamte Wissen muss nicht im Kontext passen.
* Echtzeit-Updates durch Neuerstellung des Index ohne Prompt‑Änderung.
* Natürliche Quellenangaben, da genau bekannt ist, welcher Chunk verwendet wurde.
* Gute Abdeckung von Long‑Tail‑Informationen, die vorher nicht antizipierbar waren.

### Nachteile / Fallstricke
* Chunking‑Probleme: falsche Teilung zerstört Sinnzusammenhang (z. B. „die Gebühr beträgt 25 €" ohne Kontext).
* Retrieval‑Misses: Ähnlichkeit im Vektorraum ≠ semantische Relevanz.
* Retrieval‑Overhead: Jede Query benötigt Embedding‑Call und Vektor‑Suche → Latenz & Kosten bei hohem Volumen.
* Infrastruktur‑Komplexität: Embedding‑Pipeline, Vector‑DB, Chunking‑Logik, Tuning notwendig.
* Stale Index: Wenn Quellen ändern, aber Index nicht aktualisiert wird, liefert das System falsche Antworten mit hoher Sicherheit.

### Wann RAG sinnvoll ist
* Sehr große Wissensbasen (>50 k‑100 k Token), die nicht mehr ins Modell‑Kontextfenster passen.
* Häufig wechselnde Inhalte (News, Lagerbestände, Live‑Preise), die inkrementell aktualisiert werden müssen.
* Anforderung nach Quellenangaben (Zitationen) für rechtliche, wissenschaftliche oder unternehmensinterne Anwendungen.
* Multi‑Domäne‑Systeme, bei denen ein einzelner Index über HR, Finance, IT, Legal etc. hinweg relevante Treffer liefern soll.

### Alternativen & Ergänzungen
* Fine‑Tuning kann Stil oder bestimmte Antwortformate anpassen, ersetzt jedoch kein faktisches Wissen.
* Hybridansatz: LLM‑Wiki für stabilen Kern + RAG für dynamische, große oder häufig wechselnde Inhalte.
* Parameter‑Efficient Fine‑Tuning (LoRA/QLoRA) kann RAG ergänzen, um spezifische Antwortstile zu trainieren.

### Offene Design-Fragen (aus 20260618-112056.md)
Noch ungeklärt ist, wie RAG und LLM-Wiki optimal kombiniert werden, wenn bereits große Dokumentenbestände vorliegen, deren tatsächlicher Nutzwert unklar ist. Auch der Umgang mit laufenden Dokumentenänderungen und die Frage der Interaktion mit dem LLM-Wiki (muss man alle Seiten lesen, oder reicht ein Chatbot-Zugang via RAG oder MCP-Schnittstelle?) sind noch offen. → Siehe offene Frage: `rag-llm-wiki-kombination-und-interaktion`

## Verwandte Gedanken
- [[llm-wiki-konzept]]
- [[llm-wiki-vs-rag]]
- [[wissensmanagement]]
- [[neurosymbolische-systeme]]
