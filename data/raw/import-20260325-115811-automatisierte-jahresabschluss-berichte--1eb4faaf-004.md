# Automatisierte Jahresabschluss-Berichte aus Addison (Teil 4)

Importiert aus Chat-Export · Konversation 1eb4faaf · 2026-03-25 11:58

## Frage

Was steuert Power Automate in diesem Prozess konkret — welche Schritte übernimmt es?

## Antwort

The user wants to know what Power Automate specifically controls in this process. Let me create a detailed flowchart showing the Power Automate steps.
```
This block is not supported on your current device yet.
```

Good, now let me explain the steps in prose.Power Automate übernimmt den gesamten Ablauf — von der Erkennung bis zum Druck. Die sechs Schritte im Einzelnen:

**Schritt 1 – Trigger:** Der Flow startet automatisch, sobald eine neue Word-Datei in einem überwachten Ordner auf dem Windows Server landet. Keine manuelle Auslösung nötig.

**Schritt 2 – Mandant identifizieren:** Power Automate liest den Mandantennamen oder die Mandantennummer direkt aus dem Dateipfad oder Dateinamen heraus. Daher ist eine saubere, einheitliche Ordnerstruktur auf dem Server entscheidend — das ist eine Voraussetzung, die wir noch definieren müssen.

**Schritt 3 – Konfiguration lesen:** Anhand der Mandantennummer sucht der Flow die passende Zeile in der Excel-Konfig-Tabelle. Dort steht: welches Logo, welche Kapitel, welcher Briefkopf. Ist kein Eintrag vorhanden, springt der Fehler-Handler an und schickt eine E-Mail an die Kanzlei.

**Schritte 4 & 5 – Zusammenstellung:** Power Automate zieht die konfigurierten Bausteine aus der Template-Bibliothek und fügt sie in das Dokument ein — Deckblatt, Kapitel, Logos, Platzhalter aus dem Addison-Export. Das ist technisch der komplexeste Schritt; hier kommen Word Content Controls ins Spiel.

**Schritt 6 – Ausgabe:** Das fertige Dokument wird als PDF archiviert, an den Netzwerkdrucker geschickt und eine kurze Benachrichtigung geht raus (z.B. per Outlook oder Teams).

Der kritische Punkt ist **Schritt 3**: Die Excel-Konfig-Tabelle muss sauber strukturiert sein, damit der Flow zuverlässig suchen kann. Das wäre der logische nächste Schritt — soll ich dir einen Vorschlag für den Aufbau dieser Tabelle machen?
