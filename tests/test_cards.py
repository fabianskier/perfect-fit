from pathlib import Path

import pytest

from perfect_fit.cards import Card, cut_manual, load_cards

MANUAL = """# Manual

Una introducción.

## 1. Horario
La tienda abre
a las 08:00.

## 2. Ropa interior
No se cambia.
"""


def test_each_rule_becomes_one_whole_card() -> None:
    cards = cut_manual(MANUAL, 2025, in_force=True)

    assert cards == [
        Card(2025, 1, "Horario", "La tienda abre a las 08:00.", True),
        Card(2025, 2, "Ropa interior", "No se cambia.", True),
    ]


def test_a_rule_without_text_is_rejected() -> None:
    with pytest.raises(ValueError, match="has no text"):
        cut_manual("# Manual\n\n## 1. Horario\n", 2025, in_force=True)


def test_only_the_2025_manual_is_in_force() -> None:
    cards = load_cards(Path("data"))

    assert [card.number for card in cards if card.in_force] == list(range(1, 31))
    assert {card.manual for card in cards if card.in_force} == {2025}
    assert [card.number for card in cards if not card.in_force] == list(range(1, 9))
    assert {card.manual for card in cards if not card.in_force} == {2023}
