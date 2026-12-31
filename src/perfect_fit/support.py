"""Chapter 14: a model says which rule backs each part of an answer. It needs Ollama running and two models:
ollama pull embeddinggemma
ollama pull gemma4:12b

Run it with: uv run python -m perfect_fit.support "¿Venden medias?" "No lo sé, pero te sugiero que mires en otra tienda."
Without a question and an answer, it checks what qwen told the customer with the lingerie.
"""

import sys
from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

import ollama
from pydantic import BaseModel, ValidationError

from perfect_fit.answers import write_prompt
from perfect_fit.cards import Card, load_cards
from perfect_fit.embeddings import by_meaning
from perfect_fit.old_manual import only_in_force

MODEL = "gemma4:12b"

INSTRUCTIONS = """\
Revisás las respuestas del asistente de una tienda. Te damos las reglas que recibió, la pregunta del cliente y la respuesta.
Separá la respuesta en partes: una por cada cosa que afirma o aconseja. Copiá cada parte palabra por palabra.
En `rule` poné el número de la regla que dice eso. Si ninguna regla lo dice, poné 0.
No busques si la respuesta es correcta: solo si las reglas dicen eso.
Lo que el cliente contó en su pregunta y la sugerencia de consultar en la tienda no son agregados: no los pongas en la lista.
Una conclusión que sale de una regla y de lo que contó el cliente también tiene respaldo: poné el número de esa regla."""

LINGERIE = (
    "Compré un conjunto de lencería hace 4 días y no me gustó cómo me queda. Tiene la etiqueta y tengo la factura. "
    "¿Lo puedo cambiar?"
)
ADVICE = (
    "No puedes cambiar la ropa interior, por lo que te sugiero que lo uses y lo pruebes en casa. "
    "Si no te gusta el ajuste, podrías intentar ajustarlo o buscar otro modelo en la tienda."
)


class Part(BaseModel):
    """What the model has to fill in for each part of the answer."""

    text: str
    rule: int


class Parts(BaseModel):
    parts: list[Part]


class Support(StrEnum):
    BACKED = "a rule says it"
    NOT_BACKED = "no rule says it"
    UNCLEAR = "a person has to look"


@dataclass(frozen=True, slots=True)
class Checked:
    text: str
    support: Support
    rule: Card | None = None


def ask_model(prompt: str) -> str:
    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "system", "content": INSTRUCTIONS}, {"role": "user", "content": prompt}],
        format=Parts.model_json_schema(),
        options={"temperature": 0, "num_ctx": 4096, "num_predict": 800},
        think=False,
    )
    return response.message.content or ""


def is_copied(part: str, answer: str) -> bool:
    """The model has to copy the answer, not write another one. Capital letters and the final period don't matter."""
    words = " ".join(part.split()).rstrip(".").casefold()
    return bool(words) and words in " ".join(answer.split()).casefold()


def check_part(part: Part, answer: str, found: list[Card]) -> Checked:
    """The model can only choose a rule that the assistant received."""
    if not is_copied(part.text, answer):
        return Checked(part.text, Support.UNCLEAR)
    for card in found:
        if card.number == part.rule:
            return Checked(part.text, Support.BACKED, card)
    return Checked(part.text, Support.NOT_BACKED)


def read_parts(raw: str, answer: str, found: list[Card]) -> list[Checked]:
    """A reply that can't be read, or without parts, says nothing about the answer."""
    try:
        parts = Parts.model_validate_json(raw).parts
    except ValidationError:
        parts = []
    if not parts:
        return [Checked(answer, Support.UNCLEAR)]
    return [check_part(part, answer, found) for part in parts]


def check(question: str, answer: str, found: list[Card], ask: Callable[[str], str] = ask_model) -> list[Checked]:
    prompt = f"{write_prompt(question, found)}\n\nRespuesta del asistente: {answer}"
    return read_parts(ask(prompt), answer, found)


def write_report(checked: list[Checked]) -> str:
    lines = []
    for part in checked:
        source = f"{part.rule.number}. {part.rule.title}" if part.rule else part.support.value.upper()
        lines.append(f"- {part.text}\n  {source}")
    return "\n".join(lines)


def main() -> None:
    match sys.argv[1:]:
        case []:
            question, answer = LINGERIE, ADVICE
        case [question, answer]:
            pass
        case _:
            sys.exit("Write a question and an answer, each one in quotes.")
    found = by_meaning(question, only_in_force(load_cards(Path("data"))))
    print(f"Customer: {question}\nAnswer: {answer}\n", flush=True)
    print(write_report(check(question, answer, found)))


if __name__ == "__main__":
    main()
