from pathlib import Path

import pytest

from perfect_fit.cards import Card, load_cards
from perfect_fit.questions import Question, always_the_same, find_position, load_questions


def make_card(number: int) -> Card:
    return Card(2025, number, f"Regla {number}", "Texto.", in_force=True)


@pytest.mark.parametrize(
    ("number", "position"),
    [(7, 1), (2, 3), (9, None)],
    ids=["first", "third", "not found"],
)
def test_position_of_the_right_card(number: int, position: int | None) -> None:
    found = [make_card(7), make_card(5), make_card(2)]

    assert find_position(Question("¿Cierran?", number), found) == position


def test_nothing_found_has_no_position() -> None:
    assert find_position(Question("¿Cierran?", 1), []) is None


def test_the_lazy_search_ignores_the_question() -> None:
    cards = [make_card(number) for number in range(1, 6)]

    assert always_the_same("¿Cierran?", cards) == cards[:3]


def test_every_question_has_its_card_in_force() -> None:
    in_force = {card.number for card in load_cards(Path("data")) if card.in_force}

    questions = load_questions(Path("data"))

    assert len(questions) == 12
    assert {question.card for question in questions} <= in_force
