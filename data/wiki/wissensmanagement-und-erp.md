---
konzept: wissensmanagement-und-erp
quelle: 20260619-104145.md
letzte_aktualisierung: 2026-06-22
status: unklar
verknuepft_mit: [wissensmanagement, rag-overview, neurosymbolische-systeme, rag-llm-wiki-integration, llm-wiki-vs-rag, second-brain-development-challenges, kaparthy-second-brain, second-brain-principles, llm-wiki-konzept, narm-methodik, ki-und-fuehrung]
---

# Wissensmanagement und ERP-Systeme

## Kurzfassung
ERP-Systeme (Enterprise Resource Planning) enthalten strukturierte Unternehmensdaten (z. B. Lagerbestände, Bestellungen, Gehaltsabrechnungen), die prinzipiell wertvoll für RAG-basiertes Wissensmanagement sind. Eine zentrale Herausforderung ist jedoch die oft schlechte Datenqualität (inkonsistent, veraltet, unvollständig), die vor einer Nutzung in KI-Systemen adressiert werden muss.

## Details

### Herausforderungen bei ERP-Daten
ERP-Systeme enthalten hochwertige, strukturierte Daten, die für Wissensmanagement genutzt werden könnten. Typische Probleme sind:

| **Herausforderung** | **Beschreibung** | **Beispiel** |
|---|---|---|
| **Datenqualität** | Duplikate, veraltete Einträge, fehlende Metadaten oder inkonsistente Daten. | Ein Lagerbestand wird in zwei Tabellen mit unterschiedlichen Werten erfasst. |
| **Komplexität** | ERP-Systeme sind oft nicht für KI-gestützte Abfragen optimiert. | Keine direkte API für semantische Suche. |
| **Integration** | ERP-Daten müssen extrahiert, bereinigt und in Wissenssysteme eingebunden werden. | Daten aus SAP müssen in eine Vektordatenbank für RAG übertragen werden. |
| **Skalierbarkeit** | Große ERP-Datenmengen erfordern effiziente Abfrage- und Verarbeitungsmethoden. | Langsame SQL-Abfragen bei hohen Lasten. |
| **Regelbasierte Logik** | ERP-Daten müssen oft mit Regeln verknüpft werden (z. B. Bestellautomatisierung). | „Wenn Lagerbestand < 10, dann Bestellung auslösen." |

### Lösungsansätze
1. **Datenbereinigung**: Automatisierte Tools (z. B. Python-Skripte) zur Identifikation von Duplikaten und Inkonsistenzen; ergänzt durch manuelle Prüfung.
2. **Neurosymbolische Systeme**: Regelbasierte SQL-/Cypher-Abfragen ermöglichen präzise Auswertungen trotz struktureller ERP-Komplexität.
3. **Hybridansatz mit RAG**: RAG für dynamische ERP-Daten (z. B. Lagerbestände), LLM-Wiki für stabile ERP-Richtlinien (z. B. Prozessbeschreibungen).

### Offene Fragen (Stand 2026-06-22)
- Wie viel des in ERP-Systemen gespeicherten Wissens ist tatsächlich nützlich für RAG?
- Welche Bereinigungsstrategie ist bei großen, heterogenen ERP-Datenbeständen praktikabel?
- Wie geht man mit laufenden Änderungen in ERP-Dokumenten um (Versionierung, Re-Indexing)?

## Verwandte Gedanken
- [[wissensmanagement]] (Strategien und Methoden im Überblick)
- [[rag-overview]] (Integration von ERP-Daten in RAG-Systeme)
- [[neurosymbolische-systeme]] (Regelbasierte Abfragen für strukturierte Daten)
- [[rag-llm-wiki-integration]] (Hybridarchitektur für stabile + dynamische Daten)
