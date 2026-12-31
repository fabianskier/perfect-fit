import pytest

from perfect_fit.answers import write_prompt
from perfect_fit.cards import Card
from perfect_fit.support import Checked, Support, check, read_parts, write_report

UNDERWEAR = Card(2025, 5, "Ropa interior", "No se cambia.", in_force=True)
ANSWER = "No se puede cambiar. Te sugiero que lo uses en casa."


def test_each_part_gets_its_rule_or_none() -> None:
    raw = """{"parts": [
        {"text": "No se puede cambiar.", "rule": 5},
        {"text": "Te sugiero que lo uses en casa.", "rule": 0}
    ]}"""

    assert read_parts(raw, ANSWER, [UNDERWEAR]) == [
        Checked("No se puede cambiar.", Support.BACKED, UNDERWEAR),
        Checked("Te sugiero que lo uses en casa.", Support.NOT_BACKED),
    ]


def test_a_rule_that_the_assistant_did_not_receive_backs_nothing() -> None:
    raw = '{"parts": [{"text": "No se puede cambiar.", "rule": 4}]}'

    assert read_parts(raw, ANSWER, [UNDERWEAR]) == [Checked("No se puede cambiar.", Support.NOT_BACKED)]


@pytest.mark.parametrize("text", ["no se  puede cambiar", "te sugiero que lo uses en casa."])
def test_capitals_spaces_and_the_final_period_do_not_matter(text: str) -> None:
    raw = f'{{"parts": [{{"text": "{text}", "rule": 5}}]}}'

    assert read_parts(raw, ANSWER, [UNDERWEAR]) == [Checked(text, Support.BACKED, UNDERWEAR)]


@pytest.mark.parametrize("text", ["La ropa interior no se cambia.", "", "."], ids=["other words", "empty", "period"])
def test_a_part_that_is_not_in_the_answer_is_unclear(text: str) -> None:
    raw = f'{{"parts": [{{"text": "{text}", "rule": 5}}]}}'

    assert read_parts(raw, ANSWER, [UNDERWEAR]) == [Checked(text, Support.UNCLEAR)]


@pytest.mark.parametrize(
    "raw",
    ["", '{"parts": [{"text": "No se', '{"parts": []}', '{"parts": [{"text": "No se puede cambiar."}]}'],
    ids=["empty", "cut", "no parts", "missing rule"],
)
def test_a_reply_that_cannot_be_read_leaves_the_whole_answer_to_a_person(raw: str) -> None:
    assert read_parts(raw, ANSWER, [UNDERWEAR]) == [Checked(ANSWER, Support.UNCLEAR)]


def test_the_model_reads_the_rules_the_question_and_the_answer() -> None:
    received = []

    def fake_model(prompt: str) -> str:
        received.append(prompt)
        return '{"parts": [{"text": "No se puede cambiar.", "rule": 5}]}'

    check("¿Lo cambio?", ANSWER, [UNDERWEAR], fake_model)

    assert received == [f"{write_prompt('¿Lo cambio?', [UNDERWEAR])}\n\nRespuesta del asistente: {ANSWER}"]


def test_the_report_shows_the_rule_of_each_part() -> None:
    checked = [
        Checked("No se puede cambiar.", Support.BACKED, UNDERWEAR),
        Checked("Te sugiero que lo uses en casa.", Support.NOT_BACKED),
    ]

    assert write_report(checked) == (
        "- No se puede cambiar.\n  5. Ropa interior\n- Te sugiero que lo uses en casa.\n  NO RULE SAYS IT"
    )
