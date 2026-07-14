# Persönliches Second Brain

Notizen erfassen → Second-Brain-Agent verdichtet sie zu Wiki-Wissen →
Wiki-Seiten und ihre Verknüpfungen als interaktiver Wissens-Graph ansehen.

## Setup mit Docker (empfohlen)

Voraussetzung: Docker Desktop läuft bereits.

### 1. Key konfigurieren

```powershell
copy .env.example .env
```

Dann `.env` mit einem Texteditor öffnen und den echten OpenRouter-Key
eintragen:

```
OPENROUTER_API_KEY=dein-echter-key
WIKI_AGENT_MODEL=openrouter/free
```

**Wichtig:** Die `.env`-Datei niemals teilen, committen oder in einen Chat
einfügen – sie enthält den echten Key. Sie ist bereits in `.gitignore` und
`.dockerignore` ausgeschlossen.

### 2. Bauen und starten

```powershell
docker compose up --build
```

Beim ersten Start dauert das Bauen einen Moment (Abhängigkeiten werden
installiert). Danach im Browser öffnen: `http://localhost:8000`

### 3. Stoppen / erneut starten

```powershell
docker compose down      # stoppen
docker compose up        # erneut starten (kein --build nötig, falls sich
                          # am Code nichts geändert hat)
```

Notizen und Wiki-Seiten landen im `data/`-Ordner direkt neben dem Projekt
(nicht nur im Container) – die bleiben also auch nach `docker compose down`
erhalten.

---

## Alternatives Setup ohne Docker (lokales Python)

Falls doch lieber ohne Docker:

```bash
cd secondbrain-personal
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r backend/requirements.txt
export OPENROUTER_API_KEY="dein-echter-key"
cd backend
uvicorn main:app --reload --port 8000 --host 0.0.0.0
```

## Bedienung

- **`/`** – Schnellnotiz erfassen. Landet zeitgestempelt in `data/raw/`.
- **„Second-Brain-Agent jetzt ausführen"** – verdichtet alle bisherigen
  Notizen zu Wiki-Seiten in `data/wiki/`.
- **`/wiki`** – alle Wiki-Seiten mit Status-Badge (stabil/unklar/lücke).
- **`/graph`** – interaktiver Wissens-Graph: Wiki-Seiten als Knoten,
  Verknüpfungen als Linien. Ziehen verschiebt Knoten, Scrollen zoomt,
  Klick auf einen Knoten öffnet die Seite.
- **`/gaps`** – vage Gedanken, die der Agent noch nicht zu einem
  eigenständigen Konzept verdichten konnte.

## Vom Handy aus erreichbar machen (Tailscale)

Empfehlung für deinen Fall: **Tailscale**, da rein privat genutzt und
kein eigener Server nötig ist.

1. [tailscale.com/download](https://tailscale.com/download) – auf deinem
   Rechner UND auf dem Handy installieren.
2. Mit demselben Konto (z. B. Google-Login) auf beiden Geräten anmelden.
3. Auf dem Rechner die Tailscale-IP herausfinden:
   ```powershell
   tailscale ip -4
   ```
   Liefert z. B. `100.x.x.x`.
4. Docker Compose läuft bereits mit `ports: - "8000:8000"` (siehe
   `docker-compose.yml`) – das macht den Port automatisch auf allen
   Netzwerk-Interfaces des Rechners erreichbar, also auch über Tailscale.
   Keine weitere Anpassung nötig.
5. Vom Handy aus im Browser `http://100.x.x.x:8000` öffnen – funktioniert
   überall, nicht nur im selben WLAN.

Wichtig: Der Rechner (und Docker Desktop darauf) muss dafür laufen und mit
dem Internet verbunden sein, wenn von unterwegs zugegriffen werden soll.

## Wie der Wissens-Graph funktioniert

Jede Wiki-Seite hat im Front-Matter ein Feld `verknuepft_mit: [...]`. Der
Agent setzt diese Verlinkungen aktiv über das Tool `link_concepts`, wenn er
eine thematische Nähe zwischen zwei Notizen erkennt. Der Graph liest diese
Felder aus allen Wiki-Seiten aus und stellt sie als Knoten/Kanten-Diagramm
dar (D3.js, force-directed layout, läuft komplett im Browser).

## Wissens-Graph zusätzlich in Neo4j

Optional lässt sich derselbe Wissens-Graph (Wiki-Seiten, Rohnotizen und offene
Fragen als Knoten) zusätzlich in eine Neo4j-Aura-Instanz spiegeln:

1. In `.env` die Zugangsdaten deiner Neo4j-Aura-Instanz eintragen (siehe
   `.env.example`): `NEO4J_URI`, `NEO4J_USERNAME`, `NEO4J_PASSWORD`,
   `NEO4J_DATABASE`. Ohne diese Variablen bleibt die Funktion einfach
   deaktiviert – der Rest der App läuft unverändert weiter.
2. Auf `/graph` den Button **„Nach Neo4j synchronisieren"** klicken. Das baut
   den kompletten Graphen neu auf (alte Knoten/Kanten werden vorher entfernt,
   damit archivierte Seiten nicht liegen bleiben).
3. Unter `/graph/neo4j` wird derselbe Graph dann direkt aus Neo4j gelesen und
   mit derselben D3.js-Visualisierung dargestellt. Die Daten liegen dort auch
   für Abfragen über die Neo4j-Aura-Konsole (Cypher, Bloom, …) bereit.

Die Synchronisierung läuft nur manuell (kein automatischer Hintergrund-Sync),
damit keine unerwarteten Schreibzugriffe auf die Cloud-Instanz entstehen.

## Unterschiede zum Wiki-Chatbot-Prototyp

- Eingabe erfolgt über Schnellnotizen statt Datei-Upload.
- Kein Feedback-/Bewertungsmechanismus (du bist Autor und Leser gleichzeitig).
- Agent-Schema ist auf Verdichtung persönlicher Gedanken ausgelegt, nicht auf
  Anwendungsdokumentation.
- Neu: Wissens-Graph zur Visualisierung der Verbindungen zwischen Konzepten.

## Sinnvolle nächste Schritte

1. Web-Clipping (Artikel-URLs speichern) ergänzen, sobald der Bedarf entsteht.
2. Bei Bedarf auf ein zuverlässigeres (bezahltes) Modell wechseln, falls das
   kostenlose Modell zu oft an Rate-Limits stößt.
3. Falls der Rechner nicht durchgehend läuft: Umzug auf einen kleinen
   Hosting-Anbieter (z. B. Hetzner Cloud) für 24/7-Erreichbarkeit.
