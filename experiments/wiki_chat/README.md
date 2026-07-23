# Wiki-Chat-Experiment

Rudimentäres, eigenständiges Testwerkzeug, um verschiedene Retrieval-Strategien
gegen die **stabilen** Wiki-Seiten (`status: stabil`) auszuprobieren. Bewusst
**nicht** in die Haupt-App (`backend/`, `agent/`) integriert – reiner
Experimentierordner.

Nutzt dieselbe `.env` im Projekt-Root (nur die Werte, kein Code-Import) für
`OPENROUTER_API_KEY`, `MISTRAL_API_KEY` und `NEO4J_*`.

## Setup

```bash
cd experiments/wiki_chat
pip install -r requirements.txt
```

## Nutzung

Einzelne Frage gegen eine Strategie:

```bash
python chat.py "Was ist RAG?" --strategy index
python chat.py "Was ist RAG?" --strategy graph
python chat.py "Was ist RAG?" --strategy llm
python chat.py "Was ist RAG?" --strategy embedding
```

Alle vier Strategien nebeneinander für ein paar Testfragen vergleichen:

```bash
python compare.py
python compare.py "Eigene Frage 1" "Eigene Frage 2"
```

## Die vier Strategien

| Strategie   | Funktionsweise                                                        |
|-------------|------------------------------------------------------------------------|
| `index`     | BM25-Textindex über Titel + Kurzfassung + Details (kein LLM-Call)      |
| `graph`     | BM25 für den Startknoten, dann Neo4j-Nachbarn (`VERKNUEPFT_MIT`, 1-2 Hops) |
| `llm`       | LLM bekommt alle Titel+Kurzfassungen gezeigt und wählt relevante Seiten aus |
| `embedding` | Mistral-Embeddings (`mistral-embed`) + Kosinus-Ähnlichkeit             |

Voraussetzung für `graph`: die Wiki-Seiten müssen vorher einmal über
`/graph` → „Nach Neo4j synchronisieren" in der Haupt-App synchronisiert worden sein.

## Bekannte Grenzen (bewusst, für ein rudimentäres Tool)

- Kein Caching von Embeddings – bei jedem Aufruf werden alle stabilen Seiten neu eingebettet.
- Kein Chat-Verlauf – jede Frage ist eine isolierte Anfrage.
- `compare.py` ist kein formales Eval-Framework, nur Ausgabe zum manuellen Vergleich.
