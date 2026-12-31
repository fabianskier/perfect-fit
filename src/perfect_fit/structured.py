"""Chapter 10: the model fills in two fields, so that the program knows when the rules don't answer the question.
It needs Ollama running and the two models of chapter 7.

Run it with: uv run python -m perfect_fit.structured "¿Venden bicicletas?"
Without a question, it answers three examples.
"""

import sys
from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

import ollama
from pydantic import BaseModel, ValidationError

from perfect_fit.answers import MODEL, write_prompt
from perfect_fit.cards import Card, load_cards
from perfect_fit.embeddings import by_meaning

INSTRUCTIONS = (
    "Sos el asistente de Perfect Fit, una tienda de ropa y calzado. "
    "Contestá en español simple, en dos o tres oraciones. "
    "Usá solo las reglas de la tienda que te damos. No agregues nada que no digan. "
    "En `rules_answer_it` poné true si las reglas contestan la pregunta, y false si no la contestan. "
    "Si las reglas dicen que algo no se puede, también contestan: poné true."
)

DONT_KNOW = "No lo sé. Consultá con un vendedor de la tienda."

EXAMPLES = [
    "¿Puedo pagar con transferencia?",
    "¿Venden bicicletas?",
    "Compré un bikini y no me gustó cómo me queda, ¿me lo cambian?",
]


class Reply(BaseModel):
    """What the model has to fill in, in this order."""

    rules_answer_it: bool
    answer: str


class Outcome(StrEnum):
    ANSWERED = "answered"
    NOT_IN_RULES = "the rules don't answer it"
    BROKEN = "the reply can't be read"


@dataclass(frozen=True, slots=True)
class Result:
    """`text` is what the customer reads."""

    outcome: Outcome
    text: str


def ask_model(prompt: str) -> str:
    """`format` forces the two fields. `num_predict` is a limit, because sometimes the model never finishes."""
    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "system", "content": INSTRUCTIONS}, {"role": "user", "content": prompt}],
        format=Reply.model_json_schema(),
        options={"temperature": 0, "num_ctx": 4096, "num_predict": 300},
    )
    return response.message.content or ""


def read_reply(raw: str) -> Result:
    """Only a complete reply that says `true` reaches the customer. In any other case, the text of the model is dropped."""
    try:
        reply = Reply.model_validate_json(raw)
    except ValidationError:
        return Result(Outcome.BROKEN, DONT_KNOW)
    if not reply.rules_answer_it:
        return Result(Outcome.NOT_IN_RULES, DONT_KNOW)
    text = reply.answer.strip()
    return Result(Outcome.ANSWERED, text) if text else Result(Outcome.BROKEN, DONT_KNOW)


def answer(question: str, found: list[Card], ask: Callable[[str], str] = ask_model) -> Result:
    return read_reply(ask(write_prompt(question, found)))


def main() -> None:
    cards = [card for card in load_cards(Path("data")) if card.in_force]
    for question in sys.argv[1:] or EXAMPLES:
        result = answer(question, by_meaning(question, cards))
        print(f"Customer: {question}\nOutcome: {result.outcome}\nAnswer: {result.text}\n", flush=True)


if __name__ == "__main__":
    main()
