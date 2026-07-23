# Automatisierte Jahresabschluss-Berichte aus Addison (Teil 13)

Importiert aus Chat-Export · Konversation 1eb4faaf · 2026-05-07 11:50

## Frage

Entwickle einen KI-Prompt bzw. Anweisung für eine KI die GUIs baut. Die KI soll mir ein Mockup für diesen Prozess bauen um anhand einer grafischen Oberfläche zu zeigen wie der Anwender mit diesem Prozess bzw. mit der Automatisierung interagieren kann. Also wie am Ende für den Anwender die Benutzeroberfläche aussehen könnte.

## Antwort

```
This block is not supported on your current device yet.
```

Ich baue direkt das Mockup — und zusätzlich formuliere ich den fertigen Prompt, den ihr einer GUI-KI (z.B. v0, Figma AI, Locofy) übergeben könnt.
```
This block is not supported on your current device yet.
```

Das Mockup ist vollständig klickbar — alle Menüpunkte und Tabellenzeilen sind navigierbar. Jetzt der fertige Prompt für eine GUI-KI:

---

**Prompt für v0.dev / Figma AI / Lovable / Builder.io:**

> Erstelle eine vollständige Web-Applikation für eine deutsche Steuer- und Wirtschaftsprüfungskanzlei zur Automatisierung von Jahresabschlüssen. Die App hat eine Sidebar-Navigation (Dashboard, Neuer Abschluss, Mandanten, Archiv, Einstellungen) und einen Hauptbereich.
>
> **Dashboard:** 4 Metrikkarten (heute verarbeitet, in Bearbeitung, diesen Monat, Prüfhinweise). Darunter eine Tabelle aller letzten Abschlüsse mit Spalten Mandant, Jahr, KI-Status (Badge: fertig/KI aktiv/Prüfhinweis/Fehler), Erstellt, Aktion.
>
> **Detailansicht je Abschluss:** Fortschrittsanzeige mit 5 Schritten (Trigger → Text extrahieren → Mistral KI → Word erstellen → Druck & Archiv), aktueller Schritt hervorgehoben. Daneben Mandanten-Konfigurationskarte (Name, Nummer, Rechtsform, Kapitel als Badges). Bei fertigen Abschlüssen: KI-Qualitätsbericht als Text mit Prüfhinweisen, Download-Buttons für Word und PDF.
>
> **Neuer Abschluss:** Upload-Zone für .docx-Dateien mit Hinweis auf automatischen Ordner-Trigger. Darunter manuelle Konfiguration: Mandant auswählen (Dropdown), Geschäftsjahr, Kapitel aus Konfiguration angezeigt als Badges, Button "Flow starten".
>
> **Mandanten:** Tabelle mit Mandant, Rechtsform, Kapitelanzahl, letzter Abschluss, Bearbeiten-Button. Zeile zum Anlegen neuer Mandanten.
>
> **Archiv:** Suchfeld + Jahresfilter. Tabelle mit Download-Buttons für Word und PDF je Eintrag.
>
> **Einstellungen:** Zwei Cards — n8n-Verbindung (Server-URL, Status, Ordnerpfade) und Mistral-KI (Modell, API-Key maskiert, Monatsstatistik, Button für lokale Ollama-Variante).
>
> Design: Flat, minimal, professionell. Weiße Oberflächen, 0.5px Borders, großzügige Abstände. Sidebar 200px breit. Aktiver Nav-Eintrag mit lila Akzent-Linie links (#534AB7). Status-Badges farbkodiert: grün = fertig, lila = KI aktiv, orange = Prüfhinweis, rot = Fehler. Technologie: React + Tailwind CSS. Sprache: Deutsch.

---

Der Prompt enthält alle Screens, Interaktionen und Design-Vorgaben so präzise, dass eine GUI-KI daraus direkt lauffähigen React-Code generieren kann — ohne weitere Rückfragen.
