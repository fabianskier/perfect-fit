from pathlib import Path

from perfect_fit.expected import Expected, load_expected, write_sheet
from perfect_fit.questions import load_questions


def test_the_sheet_shows_the_answer_next_to_the_facts() -> None:
    expected = Expected("¿Vence?", ["sí", "a los 12 meses"], ["que no vence"])

    sheet = write_sheet(expected, "Sí, a los 12 meses.")

    assert sheet == (
        "Customer: ¿Vence?\n"
        "Answer: Sí, a los 12 meses.\n"
        "  must say: sí\n"
        "  must say: a los 12 meses\n"
        "  must not say: que no vence"
    )


def test_the_twelve_questions_of_the_search_come_first() -> None:
    expected = load_expected(Path("data"))

    assert len(expected) == 16
    assert [row.text for row in expected[:12]] == [question.text for question in load_questions(Path("data"))]


def test_every_question_says_what_is_right_and_what_is_wrong() -> None:
    expected = load_expected(Path("data"))

    assert [row.text for row in expected if not row.must_say or not row.must_not_say] == []
