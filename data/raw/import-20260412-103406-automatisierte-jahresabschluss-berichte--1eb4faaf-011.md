# Automatisierte Jahresabschluss-Berichte aus Addison (Teil 11)

Importiert aus Chat-Export · Konversation 1eb4faaf · 2026-04-12 10:34

## Frage

wäre es auch möglich das die KI die Erstellung des Word-Dokuments übernimmt so dass keine Programmierung bzw.  notwendig wird bzw. das Python-Script passend von der KI erstellt wird?

## Antwort

Sehr gute Frage — und ja, beides ist möglich. Aber es gibt einen wichtigen Unterschied zwischen den zwei Ansätzen:
```
This block is not supported on your current device yet.
```

Gute Frage — und es gibt hier zwei grundlegend verschiedene Ansätze, die ich kurz gegenüberstellen will, bevor ich eine Empfehlung gebe:
```
This block is not supported on your current device yet.
```

Beide Ansätze sind realistisch umsetzbar — sie lösen aber unterschiedliche Probleme:

**Ansatz A — KI erstellt Word direkt (kein Skript):** Mistral liest den Addison-Export, versteht den Inhalt, generiert eine Dokumentstruktur als JSON, und ein einfacher n8n-HTTP-Node schreibt daraus das Word-Dokument. Kein Python, keine Programmierung — aber die pixelgenaue Formatierung (Schriftarten, Abstände, Tabellenlayout) ist schwerer kontrollierbar, und Mistral Cloud bekommt den vollen Dokumentinhalt zu sehen.

**Ansatz B — KI generiert das Python-Skript einmalig:** Das ist eigentlich der pragmatischste Weg für euch. Mistral schreibt das Skript einmal, ihr prüft es kurz, legt es auf dem Server ab — danach läuft alles lokal ohne KI-Kosten pro Dokument. Genau das haben wir mit dem `word_zusammenfuehren.py` bereits getan: das Skript ist KI-generiert und auf euren Anwendungsfall zugeschnitten.

**Meine klare Empfehlung: Ansatz B, und das habt ihr schon.** Das `word_zusammenfuehren.py` aus dem letzten Schritt ist genau dieses KI-generierte Skript. Wenn ihr es anpassen wollt — andere Kapitel, neues Deckblattlayout, andere Tabellen — beschreibt mir die Änderung einfach, und ich aktualisiere das Skript. Ihr müsst dafür nie selbst programmieren.

Ansatz A macht Sinn wenn ihr wollt, dass die KI den Dokumentinhalt aktiv umschreibt oder zusammenfasst — also nicht nur Bausteine zusammenfügt, sondern z.B. einen Lageberichtstext formuliert. Soll ich das als optionalen Schritt in den Flow einbauen?
