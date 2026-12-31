from pathlib import Path

from perfect_fit.cards import Card, load_cards
from perfect_fit.old_manual import only_in_force, write_report
from perfect_fit.questions import always_the_same

OLD = Card(2023, 2, "Cambio de talle", "Dentro de los 30 días.", in_force=False)
CURRENT = Card(2025, 2, "Cambio de talle", "Dentro de los 15 días.", in_force=True)


def test_only_the_cards_in_force_are_kept() -> None:
    assert only_in_force([OLD, CURRENT]) == [CURRENT]


def test_every_card_kept_from_the_real_manuals_is_from_2025() -> None:
    kept = only_in_force(load_cards(Path("data")))

    assert {card.manual for card in kept} == {2025}


def test_the_model_never_reads_an_old_rule_after_the_filter() -> None:
    received = []

    def fake_model(prompt: str) -> str:
        received.append(prompt)
        return '{"rules_answer_it": true, "answer": "No, son 15 días."}'

    report = write_report("¿Lo puedo cambiar?", only_in_force([OLD, CURRENT]), always_the_same, fake_model)

    assert "30 días" not in received[0]
    assert report == "Rules: Cambio de talle (2025)\nAnswer: No, son 15 días."
