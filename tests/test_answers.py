import pytest

from perfect_fit.answers import answer, write_prompt
from perfect_fit.cards import Card

SALE = Card(2025, 4, "Productos en oferta", "No se cambian.", in_force=True)
HOURS = Card(2025, 1, "Horario", "Abre a las 08:00.", in_force=True)


def test_the_prompt_has_the_cards_and_the_question() -> None:
    prompt = write_prompt("¿La puedo cambiar?", [SALE, HOURS])

    assert prompt == (
        "Reglas de la tienda:\n"
        "4. Productos en oferta\nNo se cambian.\n\n"
        "1. Horario\nAbre a las 08:00.\n\n"
        "Pregunta del cliente: ¿La puedo cambiar?"
    )


def test_the_model_reads_the_prompt_and_its_answer_comes_back_clean() -> None:
    received = []

    def fake_model(prompt: str) -> str:
        received.append(prompt)
        return " No se puede.\n"

    text = answer("¿La puedo cambiar?", [SALE], fake_model)

    assert text == "No se puede."
    assert received == [write_prompt("¿La puedo cambiar?", [SALE])]


def test_an_empty_answer_is_an_error() -> None:
    with pytest.raises(ValueError, match="empty answer"):
        answer("¿Abren hoy?", [HOURS], lambda prompt: " ")
