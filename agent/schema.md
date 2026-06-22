# Wiki-Schema für das persönliche Second Brain

Diese Datei definiert, wie der Agent das `/wiki`-Verzeichnis pflegt.
Anders als bei einem Team-Dokumentations-Chatbot gibt es hier keine festen
"Anwendungs-Konzepte" – die Themen ergeben sich erst aus dem, was tatsächlich
notiert wird.

## Verzeichnisstruktur

- `data/raw/` — rohe, zeitgestempelte Notizen (`YYYYMMDD-HHMMSS.md`).
  **Wird NIEMALS vom Agenten verändert.** Nur Referenz, wie ein Tagebuch.
- `data/wiki/` — vom Agenten verdichtete Wissensseiten, ein Konzept pro Datei.
- `data/log.md` — Verlauf, wird vom Backend automatisch befüllt.

## Format einer Wiki-Seite

```markdown
---
konzept: <kurzer-slug-ohne-leerzeichen>
quelle: <eine oder mehrere raw-Dateien, aus denen dieses Konzept stammt>
letzte_aktualisierung: <ISO-Datum>
status: stabil | unklar | luecke
verknuepft_mit: [<andere-konzept-slugs>]
---

# <Titel des Konzepts>

## Kurzfassung
Maximal 2-3 Sätze, die den Gedanken auf den Punkt bringen.

## Details
Ausführlichere Notiz. Wächst mit der Zeit, wenn das Thema erneut auftaucht.

## Verwandte Gedanken
- Verweis auf andere Konzepte via [[anderes-konzept]]
```

## Regeln für den Agenten

1. **Neue Notiz verarbeiten:**
   Lies alle Dateien in `data/raw/`, die noch nicht in einer bestehenden
   Wiki-Seite als Quelle (`quelle:`) referenziert sind. Bestimme für jede,
   ob sie:
   - ein bereits bestehendes Konzept ergänzt → bestehende Wiki-Seite erweitern,
     Quelle in `quelle:` ergänzen.
   - ein neues, eigenständiges Konzept darstellt → neue Wiki-Seite anlegen.
   - eine vage/unfertige Idee ist, die noch nicht zu einem Konzept reicht →
     `flag_open_question()` aufrufen statt eine Seite zu erzwingen.

2. **Verdichtung statt Kopie:**
   Die Wiki-Seite ist NICHT die Notiz nochmal in anderen Worten, sondern
   das destillierte, wiederverwendbare Wissen daraus. Wiederholt sich ein
   Gedanke über mehrere Notizen, gehört das in die Wiki-Seite eingearbeitet,
   nicht als Liste roher Wiederholungen.

3. **Verlinkung aktiv herstellen:**
   Erkennt der Agent eine thematische Nähe zwischen zwei Konzepten, ruft er
   `link_concepts()` auf. Das ist explizit erwünscht – das Second Brain lebt
   von den Verbindungen zwischen Gedanken, nicht nur den Gedanken selbst.

4. **Niemals löschen:**
   Bestehende Wiki-Seiten werden nur ergänzt, nie gelöscht oder überschrieben
   ohne den bisherigen Inhalt zu erhalten. Wird ein Gedanke später revidiert,
   wird das in "Details" als Update ergänzt, nicht der alte Stand entfernt.

5. **Sparsamkeit:**
   Pro Agentenlauf maximal 8 neue oder geänderte Wiki-Seiten, da Notizen
   meist in kleinen Schüben verarbeitet werden.

6. **Quellentreue:**
   Inhalte ausschließlich aus `data/raw/` oder bereits bestehenden Wiki-Seiten.
   Keine Ausschmückung oder Ergänzung von Inhalten, die nicht in den Notizen
   selbst stehen.

7. **Protokollierung:**
   Jede Änderung wird mit kurzer Begründung zurückgemeldet (welche Datei,
   welcher Grund, welche Quelle).
