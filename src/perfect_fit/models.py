"""Chapter 12: gives several models the same test, to know if the problem is the model or what we give it.

To see the answers of four models, already graded, without any model: uv run python -m perfect_fit.models
To give the test to another one, with Ollama running: uv run python -m perfect_fit.models qwen2.5:7b
"""

import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path

import ollama

from perfect_fit.cards import load_cards
from perfect_fit.embeddings import by_meaning
from perfect_fit.expected import Expected, load_expected, write_sheet
from perfect_fit.judge import Grade
from perfect_fit.structured import INSTRUCTIONS, Reply, answer


@dataclass(frozen=True, slots=True)
class Compared:
    """What a customer read, and the grade that a person gave."""

    question: int
    model: str
    answer: str
    person: Grade


def load_compared(folder: Path) -> list[Compared]:
    rows = tomllib.loads((folder / "compared.toml").read_text(encoding="utf-8"))["compared"]
    return [Compared(row["question"], row["model"], row["answer"], Grade(row["person"])) for row in rows]


def ask(model: str, prompt: str) -> str:
    """The same as in chapter 10, with any model. `think=False` asks for the answer without reasoning first."""
    response = ollama.chat(
        model=model,
        messages=[{"role": "system", "content": INSTRUCTIONS}, {"role": "user", "content": prompt}],
        format=Reply.model_json_schema(),
        options={"temperature": 0, "num_ctx": 4096, "num_predict": 300},
        think=False,
    )
    return response.message.content or ""


def count_grades(compared: list[Compared]) -> dict[str, list[int]]:
    """For every model: how many are right, half right and wrong."""
    models = dict.fromkeys(row.model for row in compared)
    return {
        model: [
            sum(row.model == model and row.person == grade for row in compared)
            for grade in (Grade.RIGHT, Grade.HALF, Grade.WRONG)
        ]
        for model in models
    }


def find_suspect(rows: list[Compared]) -> str:
    """`rows` are the answers of all the models to one question."""
    failed = [row.model for row in rows if row.person != Grade.RIGHT]
    if not failed:
        return "nobody failed"
    if len(failed) == len(rows):
        return "everybody failed: look first at what we gave them"
    return f"look first at the model: {', '.join(failed)}"


def write_comparison(compared: list[Compared], expected: list[Expected]) -> str:
    lines = [f"{'':<20}right  half  wrong"]
    for model, (right, half, wrong) in count_grades(compared).items():
        lines.append(f"{model:<20}{right:>5}{half:>6}{wrong:>7}")
    lines.append("")
    for number, question in enumerate(expected, start=1):
        suspect = find_suspect([row for row in compared if row.question == number])
        if suspect != "nobody failed":
            lines.append(f"{number}. {question.text}\n   {suspect}")
    return "\n".join(lines)


def main() -> None:
    folder = Path("data")
    expected = load_expected(folder)
    if len(sys.argv) == 1:
        print(write_comparison(load_compared(folder), expected))
        return
    model = sys.argv[1]
    cards = [card for card in load_cards(folder) if card.in_force]
    for number, question in enumerate(expected, start=1):
        found = by_meaning(question.text, cards)
        result = answer(question.text, found, lambda prompt: ask(model, prompt))
        print(f"{number}. {write_sheet(question, result.text)}\n", flush=True)


if __name__ == "__main__":
    main()
