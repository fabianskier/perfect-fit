"""Chapter 13: answers with both manuals mixed, and then only with the one in force. It needs Ollama running and two models:
ollama pull embeddinggemma
ollama pull gemma4:12b

Run it with: uv run python -m perfect_fit.old_manual "¿Hasta qué hora abren los sábados?"
Without a question, it answers the customer with the trousers.
"""

import sys
from collections.abc import Callable
from pathlib import Path

from perfect_fit.cards import Card, load_cards
from perfect_fit.embeddings import by_meaning
from perfect_fit.models import ask
from perfect_fit.questions import Search
from perfect_fit.structured import answer

MODEL = "gemma4:12b"

TROUSERS = (
    "Compré un pantalón hace 20 días y me quedó chico. Está sin uso, con la etiqueta y la factura. ¿Lo puedo cambiar?"
)


def only_in_force(cards: list[Card]) -> list[Card]:
    """A person wrote in `manuals.toml` which manual is in force. The model decides nothing."""
    return [card for card in cards if card.in_force]


def ask_model(prompt: str) -> str:
    return ask(MODEL, prompt)


def write_report(question: str, cards: list[Card], search: Search, ask: Callable[[str], str] = ask_model) -> str:
    found = search(question, cards)
    rules = ", ".join(f"{card.title} ({card.manual})" for card in found)
    return f"Rules: {rules}\nAnswer: {answer(question, found, ask).text}"


def main() -> None:
    cards = load_cards(Path("data"))
    for question in sys.argv[1:] or [TROUSERS]:
        print(f"Customer: {question}\n")
        print(f"Both manuals\n{write_report(question, cards, by_meaning)}\n", flush=True)
        print(f"Only the one in force\n{write_report(question, only_in_force(cards), by_meaning)}\n", flush=True)


if __name__ == "__main__":
    main()
