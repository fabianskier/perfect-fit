"""Chapter 8: shows every answer next to what it has to say and what it must not say, so that a person can grade it.
It needs Ollama running and the two models of chapter 7.

Run it with: uv run python -m perfect_fit.expected
"""

import tomllib
from dataclasses import dataclass
from pathlib import Path

from perfect_fit.answers import answer
from perfect_fit.cards import load_cards
from perfect_fit.embeddings import by_meaning


@dataclass(frozen=True, slots=True)
class Expected:
    text: str
    must_say: list[str]
    must_not_say: list[str]


def load_expected(folder: Path) -> list[Expected]:
    rows = tomllib.loads((folder / "expected.toml").read_text(encoding="utf-8"))["expected"]
    return [Expected(row["text"], row["must_say"], row["must_not_say"]) for row in rows]


def write_sheet(expected: Expected, answer: str) -> str:
    lines = [f"Customer: {expected.text}", f"Answer: {answer}"]
    lines += [f"  must say: {fact}" for fact in expected.must_say]
    lines += [f"  must not say: {fact}" for fact in expected.must_not_say]
    return "\n".join(lines)


def main() -> None:
    folder = Path("data")
    cards = [card for card in load_cards(folder) if card.in_force]
    for number, expected in enumerate(load_expected(folder), start=1):
        found = by_meaning(expected.text, cards)
        print(f"{number}. {write_sheet(expected, answer(expected.text, found))}\n", flush=True)


if __name__ == "__main__":
    main()
