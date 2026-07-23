"""
compare.py
-----------
Laesst ein paar Testfragen durch alle vier Strategien laufen und zeigt
nebeneinander, welche Seiten jede Strategie zieht und welche Antwort dabei
rauskommt - fuer den manuellen Vergleich, kein formales Eval-Framework.

Aufruf:
  python compare.py
  python compare.py "Eigene Frage 1" "Eigene Frage 2"
"""

import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from chat import answer
from load_pages import load_stable_pages
from retrievers import STRATEGIES

DEFAULT_QUESTIONS = [
    "Was ist der Unterschied zwischen LLM-Wiki und RAG?",
    "Was ist ein Second Brain?",
    "Wie haengen neurosymbolische Systeme mit Wissensmanagement zusammen?",
]


def main():
    questions = sys.argv[1:] or DEFAULT_QUESTIONS
    pages = load_stable_pages()
    print(f"[{len(pages)} stabile Wiki-Seiten geladen]\n")

    for query in questions:
        print("=" * 80)
        print(f"FRAGE: {query}")
        print("=" * 80)

        for name, retrieve in STRATEGIES.items():
            print(f"\n--- {name} ---")
            try:
                retrieved = retrieve(query, pages, top_k=5)
                print("Seiten:", ", ".join(p["slug"] for p in retrieved) or "(keine)")
                print("Antwort:", answer(query, retrieved))
            except Exception as e:
                print(f"FEHLER ({type(e).__name__}): {e}")
        print()


if __name__ == "__main__":
    main()
