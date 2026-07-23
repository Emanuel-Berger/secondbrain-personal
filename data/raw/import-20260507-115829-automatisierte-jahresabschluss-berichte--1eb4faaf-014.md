# Automatisierte Jahresabschluss-Berichte aus Addison (Teil 14)

Importiert aus Chat-Export · Konversation 1eb4faaf · 2026-05-07 11:58

## Frage

Wie lege ich eine Addison-Exportdatei im Eingangsordner ab damit der Flow automatisch startet?

## Antwort

Gute Frage — das hängt davon ab, wie Addison bei euch konfiguriert ist. Es gibt drei Wege:

**Weg 1 — Addison direkt in den Ordner exportieren (ideal)**

In Addison kann man beim Exportieren den Ausgabepfad festlegen. Ihr tragt dort direkt den Eingangsordner ein:
```
\\SERVER\Kanzlei\Automatisierung\berichte\eingang\
```
Sobald Addison die Datei dort ablegt, springt der n8n-Trigger sofort an. Das ist der sauberste Weg — keine manuelle Aktion nötig.

Damit das funktioniert, muss der Windows-Server für alle Arbeitsplätze als Netzlaufwerk eingebunden sein (z.B. als `Z:\`), und Addison braucht Schreibrechte auf diesen Ordner.

**Weg 2 — Datei manuell kopieren**

Wenn Addison den Export erstmal lokal auf dem PC ablegt, öffnet der Mitarbeiter einfach den Windows Explorer und zieht die Datei in den Eingangsordner:
```
Z:\berichte\eingang\
```
Sobald die Datei dort landet, startet der Flow — n8n überwacht den Ordner kontinuierlich. Die Datei sollte dabei eine Mandantennummer im Namen tragen, damit die KI sie richtig zuordnen kann, z.B.:
```
2024_M1042_Jahresabschluss.docx
```

**Weg 3 — Power Automate als Brücke (falls Addison keinen freien Exportpfad erlaubt)**

Falls Addison zwingend in einen festen lokalen Ordner exportiert, kann ein einfacher Power-Automate-Desktop-Flow die Datei automatisch von dort in den Netzwerkordner verschieben, sobald sie erscheint. Das wäre ein kleiner Hilfs-Flow, der nur zwei Schritte hat: Datei erkennen → in Eingangsordner verschieben.

**Was ich noch klären würde:** Erlaubt euer Addison beim Export einen frei wählbaren Ausgabepfad, oder ist der fest vorgegeben? Das entscheidet welcher Weg am sinnvollsten ist.
