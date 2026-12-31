"""Chapter 5: compares the stems of the words, not the exact words. Run it with: uv run python -m perfect_fit.stems"""

from pathlib import Path

import snowballstemmer

from perfect_fit.cards import Card, load_cards
from perfect_fit.questions import load_questions, run_test
from perfect_fit.words import rare_words, split_words

SPANISH = snowballstemmer.stemmer("spanish")


def split_stems(text: str) -> set[str]:
    return {SPANISH.stemWord(word) for word in split_words(text)}


def by_stems(question: str, cards: list[Card]) -> list[Card]:
    """The same search as chapter 4, with stems in place of words."""
    return rare_words(question, cards, split_stems)


def main() -> None:
    folder = Path("data")
    cards = [card for card in load_cards(folder) if card.in_force]
    run_test(by_stems, load_questions(folder), cards)


if __name__ == "__main__":
    main()
