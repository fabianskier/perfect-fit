"""Chapter 4: finds the cards that share words with the question. Run it with: uv run python -m perfect_fit.words"""

import re
from collections.abc import Callable
from pathlib import Path

from perfect_fit.cards import Card, load_cards
from perfect_fit.questions import load_questions, run_test


def split_words(text: str) -> set[str]:
    return set(re.findall(r"\w+", text.lower()))


def card_words(card: Card, split: Callable[[str], set[str]] = split_words) -> set[str]:
    return split(f"{card.title} {card.text}")


def best_three(points: list[float], cards: list[Card]) -> list[Card]:
    """Cards without points are left out. In a tie, the card that comes first in the manual wins."""
    ranking = sorted(zip(points, cards, strict=True), key=lambda pair: pair[0], reverse=True)
    return [card for card_points, card in ranking[:3] if card_points > 0]


def count_words(question: str, cards: list[Card]) -> list[Card]:
    """Every shared word is worth 1 point."""
    asked = split_words(question)
    return best_three([len(asked & card_words(card)) for card in cards], cards)


def rare_words(question: str, cards: list[Card], split: Callable[[str], set[str]] = split_words) -> list[Card]:
    """A shared word is worth 1 point divided by the number of cards that have it."""
    asked = split(question)
    words = [card_words(card, split) for card in cards]
    value = {word: 1 / max(1, sum(word in card for card in words)) for word in asked}
    return best_three([sum(value[word] for word in sorted(asked & card)) for card in words], cards)


def main() -> None:
    folder = Path("data")
    cards = [card for card in load_cards(folder) if card.in_force]
    questions = load_questions(folder)

    print("Every word is worth the same\n")
    run_test(count_words, questions, cards)
    print("\n\nRare words are worth more\n")
    run_test(rare_words, questions, cards)


if __name__ == "__main__":
    main()
