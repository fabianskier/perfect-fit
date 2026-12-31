"""Chapter 6: finds the cards that mean something close to the question. It needs Ollama running and the model:
ollama pull embeddinggemma

Run it with: uv run python -m perfect_fit.embeddings
"""

from collections.abc import Callable, Sequence
from functools import cache
from pathlib import Path

import ollama

from perfect_fit.cards import Card, load_cards
from perfect_fit.questions import load_questions, run_test
from perfect_fit.words import best_three

type Vector = Sequence[float]


@cache
def embed(text: str) -> Vector:
    """Turns a text into 768 numbers. `cache` remembers them, so every card goes through the model only once."""
    return ollama.embed(model="embeddinggemma", input=text, truncate=False).embeddings[0]


def closeness(one: Vector, other: Vector) -> float:
    """Multiplies the numbers in pairs and adds everything up. The higher the result, the closer the texts."""
    return sum(a * b for a, b in zip(one, other, strict=True))


def by_meaning(question: str, cards: list[Card], embed: Callable[[str], Vector] = embed) -> list[Card]:
    """The model was trained with these prefixes, one for questions and another one for documents."""
    asked = embed(f"task: search result | query: {question}")
    points = [closeness(asked, embed(f"title: {card.title} | text: {card.text}")) for card in cards]
    return best_three(points, cards)


def main() -> None:
    folder = Path("data")
    cards = [card for card in load_cards(folder) if card.in_force]
    run_test(by_meaning, load_questions(folder), cards)


if __name__ == "__main__":
    main()
