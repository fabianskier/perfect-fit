import pytest

from perfect_fit.cards import Card
from perfect_fit.embeddings import Vector, by_meaning, closeness


def make_card(number: int, title: str) -> Card:
    return Card(2025, number, title, "Texto.", in_force=True)


def fake_embed(text: str) -> Vector:
    """A map with two numbers: clothes on one side, payments on the other."""
    places = {
        "task: search result | query: ¿Acortan un jean?": [1.0, 0.0],
        "title: Pagos | text: Texto.": [0.0, 1.0],
        "title: Talles | text: Texto.": [0.6, 0.8],
        "title: Arreglos | text: Texto.": [0.8, 0.6],
    }
    return places[text]


@pytest.mark.parametrize(
    ("other", "expected"),
    [([0.6, 0.8], 1.0), ([0.8, 0.6], 0.96), ([-0.8, 0.6], 0.0)],
    ids=["same place", "close", "unrelated"],
)
def test_closeness(other: Vector, expected: float) -> None:
    assert closeness([0.6, 0.8], other) == pytest.approx(expected)


def test_the_closest_card_comes_first() -> None:
    payments, sizes, alterations = make_card(1, "Pagos"), make_card(2, "Talles"), make_card(3, "Arreglos")

    found = by_meaning("¿Acortan un jean?", [payments, sizes, alterations], fake_embed)

    assert found == [alterations, sizes]
