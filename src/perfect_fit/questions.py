"""Chapter 3: tests a search with questions whose right card we know. Run it with: uv run python -m perfect_fit.questions"""

import tomllib
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from perfect_fit.cards import Card, load_cards

type Search = Callable[[str, list[Card]], list[Card]]


@dataclass(frozen=True, slots=True)
class Question:
    text: str
    card: int


def load_questions(folder: Path) -> list[Question]:
    questions = tomllib.loads((folder / "questions.toml").read_text(encoding="utf-8"))["questions"]
    return [Question(question["text"], question["card"]) for question in questions]


def always_the_same(question: str, cards: list[Card]) -> list[Card]:
    """A lazy search: it doesn't read the question and always brings the first three cards."""
    return cards[:3]


def find_position(question: Question, found: list[Card]) -> int | None:
    """1 if the right card came first, 2 if it came second... None if it didn't come."""
    for position, card in enumerate(found, start=1):
        if card.number == question.card:
            return position
    return None


def run_test(search: Search, questions: list[Question], cards: list[Card]) -> None:
    positions = []
    for question in questions:
        position = find_position(question, search(question.text, cards))
        positions.append(position)
        print(f"{position or '-'}  card {question.card:<2}  {question.text}")

    print(f"\nFirst: {positions.count(1)} of {len(questions)}")
    print(f"In the top 3: {len(questions) - positions.count(None)} of {len(questions)}")


def main() -> None:
    folder = Path("data")
    cards = [card for card in load_cards(folder) if card.in_force]
    run_test(always_the_same, load_questions(folder), cards)


if __name__ == "__main__":
    main()
