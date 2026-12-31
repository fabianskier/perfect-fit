from langfuse import Langfuse

from perfect_fit.answers import write_prompt
from perfect_fit.cards import Card
from perfect_fit.langfuse_traces import watch_answer

SIZE = Card(2025, 2, "Cambio de talle", "Hasta 15 días.", in_force=True)
SALE = Card(2025, 4, "Productos en oferta", "No se cambian.", in_force=True)
REPLY = '{"rules_answer_it": true, "answer": "Sí."}'


def test_watching_the_steps_does_not_change_the_answer() -> None:
    nothing_is_sent = Langfuse(tracing_enabled=False)

    trace = watch_answer(
        nothing_is_sent, "¿La cambio?", [SIZE, SALE], lambda question, cards: cards[:1], lambda prompt: REPLY
    )

    assert trace.cards == [2]
    assert trace.steps[1].received == write_prompt("¿La cambio?", [SIZE])
    assert trace.steps[-1].returned == "answered: Sí."
