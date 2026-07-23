"""
retrievers.py
--------------
Vier austauschbare Retrieval-Strategien, alle mit derselben Signatur:

    retrieve(query: str, pages: list[dict], top_k: int = 5) -> list[dict]

- index_retrieve       : klassischer BM25-Index ueber Titel+Kurzfassung+Details
- graph_retrieve        : Start beim textlich aehnlichsten Knoten, dann Neo4j-Nachbarn
- llm_select_retrieve   : LLM waehlt aus allen Titel+Kurzfassungen die relevanten aus
- embedding_retrieve    : Mistral-Embeddings + Kosinus-Aehnlichkeit

Bewusst eigenstaendig (kein Import aus backend/ oder agent/).
"""

import math
import os
import re

import llm_client

# ---------- gemeinsame Hilfsfunktionen ----------------------------------------

def _page_text(page: dict) -> str:
    return f"{page['title']} {page['kurzfassung']} {page['details']}"


def _tokenize(text: str) -> list[str]:
    return re.findall(r"[a-zäöüß0-9]+", text.lower())


def _by_slug(pages: list[dict], slug: str) -> dict | None:
    return next((p for p in pages if p["slug"] == slug), None)


# ---------- 1. Index (BM25) ----------------------------------------------------

def index_retrieve(query: str, pages: list[dict], top_k: int = 5) -> list[dict]:
    from rank_bm25 import BM25Okapi

    corpus = [_tokenize(_page_text(p)) for p in pages]
    bm25 = BM25Okapi(corpus)
    scores = bm25.get_scores(_tokenize(query))
    ranked = sorted(zip(pages, scores), key=lambda x: -x[1])
    return [p for p, score in ranked[:top_k] if score > 0]


# ---------- 2. Graph (Neo4j-Nachbarschaft) --------------------------------------

def _neo4j_driver():
    import certifi
    from neo4j import GraphDatabase, TrustCustomCAs

    uri = os.environ["NEO4J_URI"]
    if uri.startswith("neo4j+s://"):
        uri = "neo4j://" + uri[len("neo4j+s://"):]
        extra = {"encrypted": True, "trusted_certificates": TrustCustomCAs(certifi.where())}
    else:
        extra = {}
    return GraphDatabase.driver(
        uri, auth=(os.environ["NEO4J_USERNAME"], os.environ["NEO4J_PASSWORD"]), **extra
    )


def graph_retrieve(query: str, pages: list[dict], top_k: int = 5) -> list[dict]:
    """
    Sucht zuerst per BM25 den besten Startknoten, holt dann dessen
    VERKNUEPFT_MIT-Nachbarn (1-2 Hops) direkt aus Neo4j.
    """
    seed_hits = index_retrieve(query, pages, top_k=1)
    if not seed_hits:
        return []
    seed_slug = seed_hits[0]["slug"]

    driver = _neo4j_driver()
    database = os.getenv("NEO4J_DATABASE") or None
    try:
        with driver.session(database=database) as session:
            result = session.run(
                "MATCH (seed:WikiPage {id: $slug})-[:VERKNUEPFT_MIT*1..2]-(neighbor:WikiPage) "
                "RETURN DISTINCT neighbor.id AS slug",
                slug=seed_slug,
            )
            neighbor_slugs = [row["slug"] for row in result]
    finally:
        driver.close()

    ordered_slugs = [seed_slug] + [s for s in neighbor_slugs if s != seed_slug]
    found = [_by_slug(pages, s) for s in ordered_slugs]
    return [p for p in found if p is not None][:top_k]


# ---------- 3. LLM waehlt selbst aus --------------------------------------------

def llm_select_retrieve(query: str, pages: list[dict], top_k: int = 5) -> list[dict]:
    listing = "\n".join(f"{p['slug']}: {p['kurzfassung']}" for p in pages)
    prompt = (
        f"Frage: {query}\n\n"
        f"Verfuegbare Wiki-Seiten (slug: kurzfassung):\n{listing}\n\n"
        f"Welche der obigen Seiten (durch ihren slug) sind relevant, um die Frage zu "
        f"beantworten? Antworte NUR mit einer kommagetrennten Liste von slugs, "
        f"maximal {top_k}, ohne weiteren Text."
    )
    raw = llm_client.chat([{"role": "user", "content": prompt}])
    slugs = [s.strip() for s in raw.replace("\n", ",").split(",") if s.strip()]
    found = [_by_slug(pages, s) for s in slugs]
    return [p for p in found if p is not None][:top_k]


# ---------- 4. Embeddings (Mistral) ---------------------------------------------

def _cosine(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))
    return dot / (norm_a * norm_b) if norm_a and norm_b else 0.0


def embedding_retrieve(query: str, pages: list[dict], top_k: int = 5) -> list[dict]:
    texts = [f"{p['title']}: {p['kurzfassung']}" for p in pages]
    page_vectors = llm_client.embed(texts)
    query_vector = llm_client.embed([query])[0]

    scored = [
        (page, _cosine(query_vector, vec))
        for page, vec in zip(pages, page_vectors)
    ]
    scored.sort(key=lambda x: -x[1])
    return [p for p, score in scored[:top_k]]


STRATEGIES = {
    "index":     index_retrieve,
    "graph":     graph_retrieve,
    "llm":       llm_select_retrieve,
    "embedding": embedding_retrieve,
}
