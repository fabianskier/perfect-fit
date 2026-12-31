from pathlib import Path

import pytest

from perfect_fit.expected import Expected, load_expected
from perfect_fit.judge import Grade
from perfect_fit.models import Compared, count_grades, find_suspect, load_compared, write_comparison


def graded(question: int, small: Grade, big: Grade) -> list[Compared]:
    return [Compared(question, "small", "...", small), Compared(question, "big", "...", big)]


def test_the_grades_are_counted_for_every_model() -> None:
    compared = graded(1, Grade.WRONG, Grade.RIGHT) + graded(2, Grade.HALF, Grade.RIGHT)

    assert count_grades(compared) == {"small": [0, 1, 1], "big": [2, 0, 0]}


@pytest.mark.parametrize(
    ("small", "big", "suspect"),
    [
        (Grade.RIGHT, Grade.RIGHT, "nobody failed"),
        (Grade.WRONG, Grade.HALF, "everybody failed: look first at what we gave them"),
        (Grade.WRONG, Grade.RIGHT, "look first at the model: small"),
    ],
)
def test_who_failed_tells_where_to_look_first(small: Grade, big: Grade, suspect: str) -> None:
    assert find_suspect(graded(1, small, big)) == suspect


def test_the_comparison_leaves_out_the_questions_that_nobody_failed() -> None:
    questions = [Expected("¿Abren hoy?", [], []), Expected("¿La cambio?", [], [])]
    compared = graded(1, Grade.RIGHT, Grade.RIGHT) + graded(2, Grade.WRONG, Grade.RIGHT)

    text = write_comparison(compared, questions)

    assert "¿La cambio?" in text
    assert "¿Abren hoy?" not in text


def test_the_four_saved_models_answered_every_question() -> None:
    folder = Path("data")
    numbers = list(range(1, len(load_expected(folder)) + 1))
    compared = load_compared(folder)

    for model in {row.model for row in compared}:
        assert [row.question for row in compared if row.model == model] == numbers
