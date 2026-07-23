# Automatisierte Jahresabschluss-Berichte aus Addison (Teil 12)

Importiert aus Chat-Export · Konversation 1eb4faaf · 2026-04-12 10:36

## Frage

erstelle bitte Ansatz A

## Antwort

Ich baue Ansatz A — Mistral liest den Addison-Export und erstellt das Word-Dokument vollständig, kein Python-Skript nötig. Dafür brauchen wir einen kleinen Hilfsdienst auf dem Server, der JSON in ein Word-Dokument umwandelt.
```
This block is not supported on your current device yet.
```


```
This block is not supported on your current device yet.
```

Gut. Die beste Architektur für Ansatz A: Mistral generiert das Dokument als strukturiertes JSON, ein kleiner Node.js-Microservice auf dem Server (einmalig installiert) wandelt dieses JSON in ein sauberes Word-Dokument um — kein Python, kein manuelles Skript, alles läuft über n8n-HTTP-Nodes.
```
This block is not supported on your current device yet.
```


```
This block is not supported on your current device yet.
```

Jetzt der n8n-Flow mit Mistral als Document-Generator:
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


```
This block is not supported on your current device yet.
```

Alle drei Dateien sind fertig. So funktioniert Ansatz A:
```
This block is not supported on your current device yet.
```

**Was ihr für die Einrichtung braucht — drei Schritte:**

Schritt 1 — Word-Service auf dem Server installieren. Den Ordner `word-service` nach `C:\Kanzlei\Automatisierung\word-service\` kopieren, dann einmalig in der Eingabeaufforderung:
```
cd C:\Kanzlei\Automatisierung\word-service
npm install
npm install -g pm2
pm2 start server.js --name word-service
pm2 save
```
Danach läuft der Service dauerhaft im Hintergrund und startet automatisch nach einem Neustart.

Schritt 2 — n8n-Flow importieren. Die `jahresabschluss_ansatz_a_flow.json` in n8n importieren und den Mistral-API-Key in den Credentials hinterlegen.

Schritt 3 — Testen. Eine Beispiel-Datei in den Eingangsordner legen und prüfen ob eine `.docx` im Archiv-Ordner erscheint.

**Der entscheidende Unterschied zu den vorherigen Flows:** Mistral liest den vollständigen Addison-Rohtext und erstellt das gesamte Dokument selbst — Struktur, Texte, Tabellen, Kapitelreihenfolge. Der Word-Service übersetzt das JSON nur noch mechanisch in eine formatierte `.docx`. Kein manuelles Skriptanpassen mehr nötig.

Wichtiger Hinweis zum Datenschutz: Bei diesem Ansatz geht der komplette Dokumentinhalt (also auch Bilanzzahlen und Mandantendaten) an die Mistral-Cloud-API. Wenn das ein Problem ist, kann Mistral alternativ lokal über Ollama auf dem eigenen Server betrieben werden — soll ich das ausarbeiten?
