import pytest

from perfect_fit.cards import Card
from perfect_fit.questions import Search
from perfect_fit.words import count_words, rare_words, split_words


def make_card(number: int, text: str) -> Card:
    return Card(2025, number, "Regla", text, in_force=True)


SALE = make_card(1, "Oferta")
HOURS = make_card(2, "La tienda y la puerta")
SHIPPING = make_card(3, "La calle y la casa")


def test_words_ignore_capitals_and_punctuation() -> None:
    assert split_words("¿Está en OFERTA? Sí, está.") == {"está", "en", "oferta", "sí"}


def test_counting_prefers_the_card_with_more_shared_words() -> None:
    assert count_words("¿La camisa y la oferta?", [SALE, HOURS, SHIPPING]) == [HOURS, SHIPPING, SALE]


def test_a_rare_word_can_beat_several_common_ones() -> None:
    cards = [HOURS, SHIPPING, make_card(4, "La caja y la bolsa"), SALE]

    assert rare_words("¿La camisa y la oferta?", cards)[0] == SALE


@pytest.mark.parametrize("search", [count_words, rare_words])
def test_a_card_without_shared_words_is_never_found(search: Search) -> None:
    assert search("jean", [SALE, HOURS, SHIPPING]) == []


@pytest.mark.parametrize("search", [count_words, rare_words])
def test_at_most_three_cards_are_found(search: Search) -> None:
    cards = [make_card(number, "Oferta") for number in range(1, 6)]

    assert search("oferta", cards) == cards[:3]
