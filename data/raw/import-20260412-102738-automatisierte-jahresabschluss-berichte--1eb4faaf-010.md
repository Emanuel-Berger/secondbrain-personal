# Automatisierte Jahresabschluss-Berichte aus Addison (Teil 10)

Importiert aus Chat-Export · Konversation 1eb4faaf · 2026-04-12 10:27

## Frage

Erstelle mir denselben Flow mit Verwendung von KI bzw. KI-Assistenten im N8N. Nutze für das LLM den Mistral AI-Knoten

## Antwort

Gerne! Ich baue den Flow neu — mit Mistral AI an den Stellen, wo KI echten Mehrwert bringt: Mandantenerkennung, Qualitätsprüfung und smarte Fehleranalyse.
```
This block is not supported on your current device yet.
```

Jetzt noch das fehlende `docx_zu_text.py` Hilfsskript, das der KI-Flow als ersten Schritt braucht:
```
This block is not supported on your current device yet.
```


```
This block is not supported on your current device yet.
```


```
This block is not supported on your current device yet.
```


```
This block is not supported on your current device yet.
```

Hier der Überblick was sich gegenüber dem Basis-Flow geändert hat — Mistral kommt an drei gezielten Stellen zum Einsatz:
```
This block is not supported on your current device yet.
```

Mistral kommt an drei Stellen zum Einsatz — jede mit einem klaren Mehrwert gegenüber dem regelbasierten Flow:

**Mistral #1 — Mandant erkennen:** Statt eines starren Regex liest die KI den Dokumenttext und extrahiert Mandantenname, Nummer, Rechtsform, Geschäftsjahr und erkannte Kapitel. Das funktioniert auch wenn Addison den Dateinamen mal anders formatiert.

**Mistral #2 — Konfig vorschlagen (Fallback):** Wenn ein Mandant noch nicht in der Excel-Tabelle steht, schlägt Mistral anhand der erkannten Rechtsform eine HGB-konforme Kapitelstruktur vor — der Flow stoppt nicht, sondern arbeitet mit einem intelligenten Standardvorschlag weiter.

**Mistral #3 — Qualitätsprüfung:** Nach der Word-Erstellung analysiert Mistral die Skript-Ausgabe und schreibt dem Sachbearbeiter eine strukturierte Mail mit konkreten Prüfhinweisen — z.B. "Für eine GmbH fehlt typischerweise der Anhang nach §284 HGB".

**Wichtiger Datenschutz-Hinweis:** Der Mistral-Cloud-Node schickt den Dokumenttext an die Mistral-API in Frankreich (EU-Server). Wenn die Mandantendaten das Haus nicht verlassen dürfen, kann Mistral alternativ lokal über Ollama betrieben werden — ich kann dafür die Konfiguration anpassen. Soll ich das ausarbeiten?
