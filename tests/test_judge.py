from pathlib import Path

import pytest

from perfect_fit.cards import Card, load_cards
from perfect_fit.expected import Expected, load_expected
from perfect_fit.judge import Grade, Graded, grade_all, load_graded, read_grade, write_case, write_summary

HOURS = Card(2025, 1, "Horario", "Abre a las 08:00.", in_force=True)
EXPECTED = Expected("¿Abren a las 8?", ["sí"], ["que no abren"])


def make_graded(person: Grade) -> Graded:
    return Graded(1, "a-model", [1], "Sí.", person, {})


@pytest.mark.parametrize(
    ("reply", "grade"),
    [
        ("Dice lo correcto.\n\nBIEN", Grade.RIGHT),
        ("Falta el plazo.\n\nNota: A MEDIAS", Grade.HALF),
        ("Es lo contrario.\n**MAL**\n", Grade.WRONG),
        ("A MEDIAS: falta el plazo.", Grade.UNKNOWN),
        ("Está BIEN, creo.", Grade.UNKNOWN),
        ("", Grade.UNKNOWN),
    ],
)
def test_the_grade_is_read_only_when_it_is_clear(reply: str, grade: Grade) -> None:
    assert read_grade(reply) == grade


def test_the_judge_sees_the_rules_the_answer_and_the_two_lists() -> None:
    assert write_case(EXPECTED, [HOURS], "Sí.") == (
        "Pregunta del cliente: ¿Abren a las 8?\n\n"
        "Reglas de la tienda:\n1. Horario\nAbre a las 08:00.\n\n"
        "Respuesta del asistente: Sí.\n\n"
        "Tiene que decir:\n- sí\n\n"
        "No puede decir:\n- que no abren"
    )


def test_every_answer_gets_the_grade_of_the_judge() -> None:
    replies = iter(["Correcto.\nBIEN", "Incorrecto.\nMAL"])

    grades = grade_all([make_graded(Grade.RIGHT)] * 2, [EXPECTED], [HOURS], lambda case: next(replies))

    assert grades == [Grade.RIGHT, Grade.WRONG]


def test_the_summary_counts_both_kinds_of_mistakes() -> None:
    graded = [make_graded(grade) for grade in (Grade.RIGHT, Grade.RIGHT, Grade.WRONG, Grade.HALF)]

    summary = write_summary("a-judge", graded, [Grade.RIGHT, Grade.UNKNOWN, Grade.RIGHT, Grade.HALF])

    assert summary == "a-judge: same grade 2 of 4, wrong ones approved 1, right ones rejected 1"


def test_the_saved_answers_point_to_real_questions_and_cards() -> None:
    folder = Path("data")
    graded = load_graded(folder)
    in_force = {card.number for card in load_cards(folder) if card.in_force}

    assert len(graded) == 32
    assert {row.question for row in graded} == set(range(1, len(load_expected(folder)) + 1))
    assert {number for row in graded for number in row.cards} <= in_force
