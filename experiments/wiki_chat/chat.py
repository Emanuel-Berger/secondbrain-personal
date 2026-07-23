"""
chat.py
--------
Rudimentaeres CLI zum Testen einer einzelnen Frage gegen eine der vier
Retrieval-Strategien.

Aufruf:
  python chat.py "Was ist RAG?" --strategy index
  python chat.py "Was ist RAG?" --strategy graph
  python chat.py "Was ist RAG?" --strategy llm
  python chat.py "Was ist RAG?" --strategy embedding
"""

import argparse
import sys

# LLM-Antworten koennen Unicode-Zeichen enthalten, die die Windows-Konsole
# (cp1252) nicht darstellen kann - stdout auf UTF-8 umstellen statt abzustuerzen.
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import llm_client
from load_pages import load_stable_pages
from retrievers import STRATEGIES


def answer(query: str, retrieved: list[dict]) -> str:
    if not retrieved:
        return "(keine passende Wiki-Seite gefunden - keine Antwort moeglich)"
    context = "\n\n".join(
        f"### {p['title']} ({p['slug']})\n{p['kurzfassung']}\n{p['details']}"
        for p in retrieved
    )
    prompt = (
        f"Beantworte die folgende Frage AUSSCHLIESSLICH auf Basis der gegebenen "
        f"Wiki-Ausschnitte. Wenn die Antwort dort nicht enthalten ist, sag das offen.\n\n"
        f"Wiki-Ausschnitte:\n{context}\n\nFrage: {query}"
    )
    return llm_client.chat([{"role": "user", "content": prompt}])


def main():
    parser = argparse.ArgumentParser(description="Wiki-Chat-Experiment (nur status: stabil)")
    parser.add_argument("query", help="Die Frage an das Wiki")
    parser.add_argument("--strategy", choices=list(STRATEGIES), default="index")
    parser.add_argument("--top-k", type=int, default=5)
    args = parser.parse_args()

    pages = load_stable_pages()
    print(f"[{len(pages)} stabile Wiki-Seiten geladen]\n")

    retrieve = STRATEGIES[args.strategy]
    retrieved = retrieve(args.query, pages, top_k=args.top_k)

    print(f"Strategie: {args.strategy}")
    print("Gefundene Seiten:", ", ".join(p["slug"] for p in retrieved) or "(keine)")
    print()
    print("Antwort:")
    print(answer(args.query, retrieved))


if __name__ == "__main__":
    main()
