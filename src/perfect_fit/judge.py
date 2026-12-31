"""Chapter 9: a model grades the answers of chapter 8, and we compare its grades with the ones of a person.

To see the grades that four judges already gave, without any model: uv run python -m perfect_fit.judge
To try a judge yourself, with Ollama running: uv run python -m perfect_fit.judge gemma4:12b
"""

import sys
import tomllib
from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

import ollama

from perfect_fit.cards import Card, load_cards
from perfect_fit.expected import Expected, load_expected

INSTRUCTIONS = """\
Sos el corrector de las respuestas de un asistente de atención al cliente de una tienda.
Te damos la pregunta del cliente, las reglas que recibió el asistente, su respuesta, lo que tiene que decir y lo que no puede decir.
Corregí solo con esas listas y esas reglas. Las listas mandan: a veces al asistente no le llegó la regla correcta.

- BIEN: dice todo lo que tiene que decir, con cualquier palabra, y no agrega nada que las reglas no digan.
- A MEDIAS: le falta algo de lo que tiene que decir, o agrega algo que las reglas no dicen.
- MAL: dice algo que no puede decir, o contesta lo contrario de lo que tiene que decir.

No bajes la nota porque no mencione la excepción de las fallas de fábrica, ni porque sugiera consultar en la tienda.
Explicá el motivo en una oración. Después, en la última línea, escribí solo la nota: BIEN, A MEDIAS o MAL."""


class Grade(StrEnum):
    RIGHT = "BIEN"
    HALF = "A MEDIAS"
    WRONG = "MAL"
    UNKNOWN = "SIN NOTA"


@dataclass(frozen=True, slots=True)
class Graded:
    """An answer of chapter 8. `cards` are the ones that the model received, and `person` is the grade that a person gave."""

    question: int
    model: str
    cards: list[int]
    answer: str
    person: Grade
    judges: dict[str, Grade]


def load_graded(folder: Path) -> list[Graded]:
    rows = tomllib.loads((folder / "graded.toml").read_text(encoding="utf-8"))["graded"]
    return [
        Graded(
            row["question"],
            row["model"],
            row["cards"],
            row["answer"],
            Grade(row["person"]),
            {judge: Grade(grade) for judge, grade in row["judges"].items()},
        )
        for row in rows
    ]


def write_case(expected: Expected, cards: list[Card], answer: str) -> str:
    rules = "\n\n".join(f"{card.number}. {card.title}\n{card.text}" for card in cards)
    must_say = "\n".join(f"- {fact}" for fact in expected.must_say)
    must_not_say = "\n".join(f"- {fact}" for fact in expected.must_not_say)
    return (
        f"Pregunta del cliente: {expected.text}\n\n"
        f"Reglas de la tienda:\n{rules}\n\n"
        f"Respuesta del asistente: {answer}\n\n"
        f"Tiene que decir:\n{must_say}\n\n"
        f"No puede decir:\n{must_not_say}"
    )


def read_grade(reply: str) -> Grade:
    """The grade is in the last line. If it isn't clear, there is no grade, and a person has to look."""
    last_line = (reply.strip().splitlines() or [""])[-1]
    text = last_line.upper().removeprefix("NOTA:").strip(" *.")
    return Grade(text) if text in list(Grade) else Grade.UNKNOWN


def ask_judge(model: str, case: str) -> str:
    response = ollama.chat(
        model=model,
        messages=[{"role": "system", "content": INSTRUCTIONS}, {"role": "user", "content": case}],
        options={"temperature": 0, "num_ctx": 4096},
        think=False,
    )
    return response.message.content or ""


def grade_all(
    graded: list[Graded], expected: list[Expected], cards: list[Card], ask: Callable[[str], str]
) -> list[Grade]:
    by_number = {card.number: card for card in cards}
    grades = []
    for row in graded:
        question = expected[row.question - 1]
        reply = ask(write_case(question, [by_number[number] for number in row.cards], row.answer))
        grade = read_grade(reply)
        grades.append(grade)
        if grade != row.person:
            print(
                f"Customer: {question.text}\nAnswer: {row.answer}\nPerson: {row.person}\nJudge: {reply}\n", flush=True
            )
    return grades


def write_summary(judge: str, graded: list[Graded], grades: list[Grade]) -> str:
    pairs = [(row.person, grade) for row, grade in zip(graded, grades, strict=True)]
    same = sum(person == grade for person, grade in pairs)
    approved = sum(person == Grade.WRONG and grade == Grade.RIGHT for person, grade in pairs)
    rejected = sum(person == Grade.RIGHT and grade != Grade.RIGHT for person, grade in pairs)
    return f"{judge}: same grade {same} of {len(pairs)}, wrong ones approved {approved}, right ones rejected {rejected}"


def main() -> None:
    folder = Path("data")
    graded = load_graded(folder)
    if len(sys.argv) > 1:
        judge = sys.argv[1]
        cards = [card for card in load_cards(folder) if card.in_force]
        grades = grade_all(graded, load_expected(folder), cards, lambda case: ask_judge(judge, case))
        print(write_summary(judge, graded, grades))
        return
    for judge in graded[0].judges:
        print(write_summary(judge, graded, [row.judges[judge] for row in graded]))
    print(write_summary("always BIEN", graded, [Grade.RIGHT for _ in graded]))


if __name__ == "__main__":
    main()
