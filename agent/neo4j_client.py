"""
neo4j_client.py
-----------------
Optionaler Sync des Wissensgraphen (graph_builder.build_graph()) in eine
Neo4j-Aura-Instanz - zusaetzlich zur lokalen D3.js-Darstellung unter /graph,
die weiterhin direkt aus data/wiki/ und data/raw/ gebaut wird.

Konfiguration ausschliesslich ueber Umgebungsvariablen (siehe .env.example):
  NEO4J_URI       z.B. neo4j+s://xxxx.databases.neo4j.io
  NEO4J_USERNAME
  NEO4J_PASSWORD
  NEO4J_DATABASE  (bei Aura meist identisch mit der Instanz-ID)

Fehlt eine dieser Variablen, ist Neo4j schlicht deaktiviert und die
betroffenen Routen zeigen einen Hinweis statt zu crashen - gleiches Prinzip
wie bei fehlendem LLM-API-Key in llm_provider.py.

Labels/Beziehungstypen werden bewusst ueber feste Dictionaries (_LABELS,
_REL_TYPES) auf Cypher-Bezeichner gemappt statt Werte aus den Graphdaten
direkt in den Cypher-String zu interpolieren, damit hier keine
Cypher-Injection ueber Wiki-Inhalte/LLM-Ausgaben moeglich ist.

TLS-Vertrauensstellung: der neo4j-Treiber nutzt bei "neo4j+s://"/"bolt+s://"
standardmaessig den Betriebssystem-Zertifikatsspeicher. Auf manchen Rechnern
(z.B. schlanke/portable Python-Installationen unter Windows) ist dieser
unvollstaendig, wodurch die Aura-Zertifikatskette faelschlich als nicht
vertrauenswuerdig abgelehnt wird ("self-signed certificate in certificate
chain"), obwohl die Verbindung legitim ist. Deshalb wird hier stattdessen
explizit das certifi-CA-Bundle vertraut - dieselbe Quelle, die httpx (siehe
llm_provider.py) ohnehin schon verwendet.
"""

import os
from contextlib import contextmanager

import certifi
from neo4j import GraphDatabase, TrustCustomCAs

_driver = None


class Neo4jNotConfigured(Exception):
    """Wird ausgeloest wenn NEO4J_URI/NEO4J_USERNAME/NEO4J_PASSWORD fehlen."""
    pass


def is_configured() -> bool:
    return bool(
        os.getenv("NEO4J_URI")
        and os.getenv("NEO4J_USERNAME")
        and os.getenv("NEO4J_PASSWORD")
    )


def _driver_kwargs(uri: str) -> tuple[str, dict]:
    """
    Wandelt ein "+s"-Schema (feste TLS-Konfiguration, kein Override moeglich)
    in das entsprechende Basis-Schema um und aktiviert Verschluesselung +
    certifi-CA-Vertrauen explizit darueber. "+ssc" (Trust-All, nur fuer
    selbstsignierte Test-Instanzen) und Klartext-Schemata bleiben unveraendert.
    """
    for scheme, base in (("neo4j+s://", "neo4j://"), ("bolt+s://", "bolt://")):
        if uri.startswith(scheme):
            new_uri = base + uri[len(scheme):]
            return new_uri, {
                "encrypted": True,
                "trusted_certificates": TrustCustomCAs(certifi.where()),
            }
    return uri, {}


def _get_driver():
    global _driver
    if not is_configured():
        raise Neo4jNotConfigured(
            "NEO4J_URI / NEO4J_USERNAME / NEO4J_PASSWORD sind nicht vollstaendig "
            "als Umgebungsvariablen gesetzt."
        )
    if _driver is None:
        uri, extra_kwargs = _driver_kwargs(os.environ["NEO4J_URI"])
        _driver = GraphDatabase.driver(
            uri,
            auth=(os.environ["NEO4J_USERNAME"], os.environ["NEO4J_PASSWORD"]),
            **extra_kwargs,
        )
    return _driver


@contextmanager
def _session():
    driver = _get_driver()
    database = os.getenv("NEO4J_DATABASE") or None
    session = driver.session(database=database)
    try:
        yield session
    finally:
        session.close()


def close_driver():
    """Schliesst die Treiber-Verbindung sauber (beim FastAPI-Shutdown)."""
    global _driver
    if _driver is not None:
        _driver.close()
        _driver = None


# Knoten-Typ (aus graph_builder.build_graph) -> Neo4j-Label
_LABELS = {
    "wiki":     "WikiPage",
    "raw":      "RawNote",
    "question": "Question",
}

# Beziehungsname (aus graph_builder.build_graph) -> Neo4j-Beziehungstyp
_REL_TYPES = {
    "VERKNUEPFT_MIT": "VERKNUEPFT_MIT",
    "GESCHRIEBEN_ZU": "GESCHRIEBEN_ZU",
    "BEANTWORTET_IN": "BEANTWORTET_IN",
    "OFFEN_ZU":       "OFFEN_ZU",
}


def _any_label_clause(var: str) -> str:
    """Erzeugt z.B. 'n:WikiPage OR n:RawNote OR n:Question' fuer die Variable 'n'."""
    return " OR ".join(f"{var}:{lbl}" for lbl in _LABELS.values())


def sync_graph(nodes: list[dict], edges: list[dict]) -> dict:
    """
    Spiegelt den uebergebenen Graphen (Format wie graph_builder.build_graph())
    komplett nach Neo4j: loescht zuerst alle bekannten Knoten-Labels, damit
    archivierte/geloeschte Seiten nicht als Karteileichen liegen bleiben, und
    baut den Graphen dann per MERGE neu auf.
    """
    with _session() as session:
        session.run(f"MATCH (n) WHERE {_any_label_clause('n')} DETACH DELETE n")

        nodes_written = 0
        for node in nodes:
            label = _LABELS.get(node.get("type"))
            if not label:
                continue
            session.run(
                f"MERGE (n:{label} {{id: $id}}) "
                "SET n.label = $label_text, n.status = $status, "
                "n.preview = $preview, n.url = $url",
                id=node["id"],
                label_text=node.get("label", node["id"]),
                status=node.get("status"),
                preview=node.get("preview"),
                url=node.get("url"),
            )
            nodes_written += 1

        edges_written = 0
        for edge in edges:
            rel_type = _REL_TYPES.get(edge.get("relation", "VERKNUEPFT_MIT"), "VERKNUEPFT_MIT")
            result = session.run(
                f"MATCH (a {{id: $source}}), (b {{id: $target}}) "
                f"MERGE (a)-[:{rel_type}]->(b) "
                "RETURN a",
                source=edge["source"],
                target=edge["target"],
            )
            if result.peek() is not None:
                edges_written += 1

    return {"nodes_written": nodes_written, "edges_written": edges_written}


def fetch_graph() -> dict:
    """
    Liest den Graphen direkt aus Neo4j zurueck, im selben
    {'nodes': [...], 'edges': [...]} Format wie graph_builder.build_graph(),
    damit dieselbe D3.js-Darstellung wiederverwendet werden kann.
    """
    nodes = []
    edges = []
    with _session() as session:
        node_result = session.run(
            f"MATCH (n) WHERE {_any_label_clause('n')} "
            "RETURN n.id AS id, n.label AS label, labels(n) AS labels, "
            "n.status AS status, n.preview AS preview, n.url AS url"
        )
        for row in node_result:
            node_type = next(
                (t for t, lbl in _LABELS.items() if lbl in (row["labels"] or [])),
                "wiki",
            )
            nodes.append({
                "id":      row["id"],
                "label":   row["label"] or row["id"],
                "type":    node_type,
                "status":  row["status"],
                "preview": row["preview"],
                "url":     row["url"],
            })

        edge_result = session.run(
            f"MATCH (a)-[r]->(b) WHERE {_any_label_clause('a')} "
            "RETURN a.id AS source, b.id AS target, type(r) AS relation"
        )
        for row in edge_result:
            edges.append({
                "source":   row["source"],
                "target":   row["target"],
                "relation": row["relation"],
            })

    return {"nodes": nodes, "edges": edges}
