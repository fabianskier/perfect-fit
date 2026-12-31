import pytest

from perfect_fit.cards import Card
from perfect_fit.stems import by_stems, split_stems
from perfect_fit.words import rare_words


def make_card(number: int, text: str) -> Card:
    return Card(2025, number, "Regla", text, in_force=True)


@pytest.mark.parametrize(
    ("one", "other"),
    [("camisa", "camisas"), ("llegó", "llega"), ("Pantalón", "PANTALONES")],
)
def test_forms_of_a_word_share_the_stem(one: str, other: str) -> None:
    assert split_stems(one) == split_stems(other)


def test_different_ideas_keep_different_stems() -> None:
    assert not split_stems("lencería") & split_stems("ropa interior")


def test_stems_find_a_card_that_exact_words_miss() -> None:
    cards = [make_card(1, "Abre temprano."), make_card(2, "Si el pedido no llega, se busca.")]

    assert rare_words("¿Llegó?", cards) == []
    assert by_stems("¿Llegó?", cards) == [cards[1]]
