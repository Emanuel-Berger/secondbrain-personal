# Automatisierte Jahresabschluss-Berichte aus Addison (Teil 9)

Importiert aus Chat-Export · Konversation 1eb4faaf · 2026-04-12 10:21

## Frage

ja

## Antwort

Ich erstelle beides — zuerst die Ordnerstruktur als Setup-Skript, dann das Python-Skript für die Word-Zusammenführung.
```
This block is not supported on your current device yet.
```


```
This block is not supported on your current device yet.
```

Gut — ich nutze `python-docx` für die Word-Manipulation, da das direkt auf dem Server läuft ohne zusätzliche Abhängigkeiten. Jetzt erstelle ich beide Dateien:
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

Beide Dateien sind fertig. Hier was ihr damit macht:

**Schritt 1 — `setup_ordnerstruktur.bat` als Administrator ausführen.** Das legt die gesamte Ordnerstruktur unter `C:\Kanzlei\Automatisierung\` an, installiert `python-docx` automatisch und erstellt eine Beispiel-CSV als Vorlage für die Mandanten-Konfiguration.

**Schritt 2 — `word_zusammenfuehren.py` nach `C:\Kanzlei\Automatisierung\skripte\` kopieren.** Das Skript übernimmt dann den eigentlichen Kern: Logo rechtsbündig einfügen, Briefkopf-Template laden, Addison-Export anhängen, alle konfigurierten Kapitel-Bausteine mit Seitenumbrüchen zusammenfügen und `{{MANDANT}}` / `{{JAHR}}` / `{{DATUM}}` in allen Templates ersetzen. Fehler landen automatisch im Log-Ordner.

**Was ihr noch manuell erstellen müsst** bevor der erste Lauf klappt: die Word-Templates für Briefkopf und Kapitel (z.B. `deckblatt.docx`, `bilanz.docx`) im Templates-Ordner hinterlegen, und die `mandanten_konfig.xlsx` mit euren ersten Mandanten befüllen.

Soll ich als nächstes eine Vorlage für die Kapitel-Templates (`deckblatt.docx`, `bilanz.docx`) erstellen, oder zuerst die Mandanten-Konfigurationstabelle mit der richtigen Excel-Struktur?
