# Automatisierte Jahresabschluss-Berichte aus Addison (Teil 15)

Importiert aus Chat-Export · Konversation 1eb4faaf · 2026-05-07 11:59

## Frage

Wie lege ich einen neuen Mandanten an?

## Antwort

Das läuft komplett ohne Software-Kenntnisse — nur Excel und ein Ordner. Drei Schritte:

**Schritt 1 — Excel-Konfigurationstabelle öffnen**

Die Datei liegt auf dem Server unter:
```
\\SERVER\Kanzlei\Automatisierung\konfiguration\mandanten_konfig.xlsx
```
Dort einfach eine neue Zeile eintragen. Die Spalten sind:

| Spalte | Beispiel | Erklärung |
|---|---|---|
| MandantNr | M1043 | Eindeutige Nummer, fortlaufend |
| MandantName | Huber GmbH | Vollständiger Firmenname |
| Rechtsform | GmbH | GmbH, AG, GbR, etc. |
| Kapitel | Deckblatt,Bilanz,GuV,Anhang | Kommasepariert, exakt so schreiben |
| Briefkopf | standard | Name des Briefkopf-Templates |
| Logo | M1043_logo.png | Dateiname des Logos |
| Drucker | \\SERVER\Drucker-EG | Netzwerkpfad des Druckers |
| ArchivPfad | \\SERVER\Kanzlei\Automatisierung\berichte\archiv | Meist gleich für alle |
| BenachrichtigungEmail | mustermann@kanzlei.de | Wer die Fertig-Mail bekommt |

Speichern — fertig mit dem Haupteintrag.

**Schritt 2 — Logo ablegen**

Das Logo des Mandanten (PNG oder JPG, ca. 300×120 Pixel) in den Logo-Ordner kopieren:
```
\\SERVER\Kanzlei\Automatisierung\logos\M1043_logo.png
```
Der Dateiname muss exakt dem übereinstimmen, was ihr in der Excel-Spalte "Logo" eingetragen habt. Falls kein individuelles Logo nötig ist, tragt ihr einfach `standard_logo.png` ein — das liegt bereits im Ordner.

**Schritt 3 — Kapitel prüfen**

Für jeden Kapitel-Namen den ihr in der Excel-Zeile eingetragen habt, muss ein Word-Template im Templates-Ordner existieren:
```
\\SERVER\Kanzlei\Automatisierung\templates\bilanz.docx
\\SERVER\Kanzlei\Automatisierung\templates\guv.docx
```
Die Standard-Kapitel (Deckblatt, Bilanz, GuV, Anhang, Lagebericht) sollten dort bereits hinterlegt sein. Nur wenn ihr für diesen Mandanten ein ganz eigenes Kapitel wollt, müsst ihr ein neues Template erstellen.

**Testen:** Einfach eine Addison-Exportdatei mit der neuen Mandantennummer im Namen in den Eingangsordner legen — der Flow erkennt den Mandanten beim nächsten Lauf automatisch über die Excel-Tabelle.

Soll ich euch eine Vorlage für ein Word-Kapitel-Template erstellen, damit ihr wisst wie es aufgebaut sein muss?
