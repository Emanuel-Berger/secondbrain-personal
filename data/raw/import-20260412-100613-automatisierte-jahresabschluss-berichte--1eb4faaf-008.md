# Automatisierte Jahresabschluss-Berichte aus Addison (Teil 8)

Importiert aus Chat-Export · Konversation 1eb4faaf · 2026-04-12 10:06

## Frage

Erstelle mir einen Flow für N8N für die Prozess-Schritte aus der Power-Automate-Prozessschritte

## Antwort

Gerne! Zur Erinnerung — das waren die 6 Schritte: Trigger → Mandant identifizieren → Konfiguration lesen → Module zusammenstellen → Word erzeugen → Ausgabe.

Ich baue das als importierbaren n8n-Flow direkt auf eurem Server.
```
This block is not supported on your current device yet.
```


```
This block is not supported on your current device yet.
```


```
This block is not supported on your current device yet.
```

Den Flow könnt ihr direkt in n8n importieren: in der n8n-Oberfläche oben rechts auf die drei Punkte klicken → "Import from JSON" → Datei hochladen.

Was der Flow enthält:

Alle 6 Prozessschritte sind als n8n-Nodes abgebildet. Der Trigger überwacht den Eingangsordner auf `.docx`-Dateien. Die Mandantenerkennung läuft per JavaScript-Code-Node und liest die Nummer aus Dateiname oder Pfad. Die Konfiguration wird direkt aus der Excel-Tabelle auf dem Server geladen — kein Cloud-Zugriff. Word-Zusammenführung und PDF-Export laufen über Python-Skripte (`python-docx`), die auf dem Server hinterlegt werden. Am Ende gehen Druckjob, PDF-Archiv und Erfolgs-Mail parallel raus. Der Fehler-Handler schickt eine Mail wenn ein Mandant noch nicht in der Konfig-Tabelle steht.

**Nächster konkreter Schritt:** Damit der Flow funktioniert, braucht ihr zwei Dinge auf dem Server: die Ordnerstruktur und die Python-Skripte für die Word-Zusammenführung. Soll ich die Ordnerstruktur und das Python-Skript `word_zusammenfuehren.py` als nächstes ausarbeiten?
