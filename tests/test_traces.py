import json
from pathlib import Path

import pytest

from perfect_fit.answers import write_prompt
from perfect_fit.cards import Card
from perfect_fit.traces import Trace, check_search, save, trace_answer, write_trace

SIZE = Card(2025, 2, "Cambio de talle", "Hasta 15 días.", in_force=True)
SALE = Card(2025, 4, "Productos en oferta", "No se cambian.", in_force=True)
REPLY = '{"rules_answer_it": true, "answer": "Sí."}'


def shirt_trace() -> Trace:
    return trace_answer("¿La cambio?", [SIZE, SALE], lambda question, cards: cards[:1], lambda prompt: REPLY)


def test_every_step_keeps_what_came_in_and_what_came_out() -> None:
    trace = shirt_trace()

    assert trace.cards == [2]
    assert [(step.name, step.received, step.returned) for step in trace.steps] == [
        ("search", "¿La cambio?", "2. Cambio de talle"),
        ("model", write_prompt("¿La cambio?", [SIZE]), REPLY),
        ("program", REPLY, "answered: Sí."),
    ]


def test_a_new_trace_goes_after_the_old_ones(tmp_path: Path) -> None:
    file = tmp_path / "results" / "traces.jsonl"

    save(shirt_trace(), file)
    save(shirt_trace(), file)

    lines = file.read_text(encoding="utf-8").splitlines()
    assert [json.loads(line)["question"] for line in lines] == ["¿La cambio?", "¿La cambio?"]


@pytest.mark.parametrize(
    ("right_card", "message"),
    [(4, "start with the search"), (2, "look at the model"), (None, "read the trace")],
)
def test_the_right_card_tells_where_to_look(right_card: int | None, message: str) -> None:
    assert message in check_search(shirt_trace(), right_card)


def test_the_printed_trace_shows_the_steps_in_order() -> None:
    text = write_trace(shirt_trace())

    assert text.index("[search") < text.index("[model") < text.index("[program")
