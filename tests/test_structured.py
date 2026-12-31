import pytest

from perfect_fit.answers import write_prompt
from perfect_fit.cards import Card
from perfect_fit.structured import DONT_KNOW, Outcome, Reply, Result, answer, read_reply

SWIMWEAR = Card(2025, 5, "Ropa interior y trajes de baño", "No se cambian.", in_force=True)


def test_a_no_from_the_rules_reaches_the_customer() -> None:
    result = read_reply('{"rules_answer_it": true, "answer": " No se puede cambiar. "}')

    assert result == Result(Outcome.ANSWERED, "No se puede cambiar.")


def test_the_text_is_dropped_when_the_rules_do_not_answer() -> None:
    result = read_reply('{"rules_answer_it": false, "answer": "No se permiten mascotas."}')

    assert result == Result(Outcome.NOT_IN_RULES, DONT_KNOW)


@pytest.mark.parametrize(
    "raw",
    [
        "",
        "No lo sé.",
        '{"rules_answer_it": true, "answer": "Sí, se puede',
        '{"answer": "Sí, se puede."}',
        '{"rules_answer_it": true, "answer": " "}',
    ],
    ids=["empty", "free text", "cut", "missing field", "blank answer"],
)
def test_a_reply_that_cannot_be_read_is_not_shown(raw: str) -> None:
    assert read_reply(raw) == Result(Outcome.BROKEN, DONT_KNOW)


def test_the_model_reads_the_cards_and_the_question() -> None:
    received = []

    def fake_model(prompt: str) -> str:
        received.append(prompt)
        return '{"rules_answer_it": true, "answer": "No."}'

    assert answer("¿Me lo cambian?", [SWIMWEAR], fake_model) == Result(Outcome.ANSWERED, "No.")
    assert received == [write_prompt("¿Me lo cambian?", [SWIMWEAR])]


def test_the_model_fills_in_the_field_before_the_answer() -> None:
    assert list(Reply.model_json_schema()["properties"]) == ["rules_answer_it", "answer"]
