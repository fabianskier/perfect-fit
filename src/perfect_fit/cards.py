"""Chapter 2: cuts the manuals into cards, one per rule. Run it with: uv run python -m perfect_fit.cards"""

import tomllib
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class Card:
    manual: int
    number: int
    title: str
    text: str
    in_force: bool


def cut_manual(manual: str, year: int, in_force: bool) -> list[Card]:
    """Every rule starts with a line like `## 5. Underwear`. What comes before the first one isn't a rule."""
    cards = []
    for rule in manual.split("\n## ")[1:]:
        heading, _, body = rule.partition("\n")
        number, _, title = heading.partition(". ")
        text = " ".join(body.split())
        if not text:
            raise ValueError(f"rule {heading!r} of the {year} manual has no text")
        cards.append(Card(year, int(number), title, text, in_force))
    return cards


def load_cards(folder: Path) -> list[Card]:
    manuals = tomllib.loads((folder / "manuals.toml").read_text(encoding="utf-8"))["manuals"]
    cards = []
    for manual in manuals:
        text = (folder / manual["file"]).read_text(encoding="utf-8")
        cards += cut_manual(text, manual["year"], manual["in_force"])
    return cards


def main() -> None:
    cards = load_cards(Path("data"))
    in_force = [card for card in cards if card.in_force]
    print(f"{len(cards)} cards: {len(in_force)} in force and {len(cards) - len(in_force)} old\n")
    for card in cards:
        mark = "in force" if card.in_force else "old"
        print(f"[{card.manual}, {mark}] {card.number}. {card.title}")


if __name__ == "__main__":
    main()
