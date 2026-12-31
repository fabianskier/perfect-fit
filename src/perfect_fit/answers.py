"""Chapter 7: finds three cards and asks a model to answer with them. It needs Ollama running and two models:
ollama pull embeddinggemma
ollama pull qwen2.5:7b

Run it with: uv run python -m perfect_fit.answers "¿Puedo pagar con transferencia?"
Without a question, it answers the four customers.
"""

import sys
from collections.abc import Callable
from pathlib import Path

import ollama

from perfect_fit.cards import Card, load_cards
from perfect_fit.embeddings import by_meaning
from perfect_fit.questions import load_questions

MODEL = "qwen2.5:7b"

INSTRUCTIONS = (
    "Sos el asistente de Perfect Fit, una tienda de ropa y calzado. "
    "Contestá en español simple, en dos o tres oraciones. "
    "Usá solo las reglas de la tienda que te damos. No agregues nada que no digan. "
    "Si las reglas no contestan la pregunta, decí que no lo sabés."
)


def write_prompt(question: str, cards: list[Card]) -> str:
    rules = "\n\n".join(f"{card.number}. {card.title}\n{card.text}" for card in cards)
    return f"Reglas de la tienda:\n{rules}\n\nPregunta del cliente: {question}"


def ask_model(prompt: str) -> str:
    """Temperature 0 makes the model pick the most likely words, so the answers change as little as possible."""
    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "system", "content": INSTRUCTIONS}, {"role": "user", "content": prompt}],
        options={"temperature": 0, "num_ctx": 4096},
    )
    return response.message.content or ""


def answer(question: str, found: list[Card], ask: Callable[[str], str] = ask_model) -> str:
    text = ask(write_prompt(question, found)).strip()
    if not text:
        raise ValueError(f"the model gave an empty answer to {question!r}")
    return text


def main() -> None:
    folder = Path("data")
    cards = [card for card in load_cards(folder) if card.in_force]
    questions = sys.argv[1:] or [question.text for question in load_questions(folder)[:4]]
    for question in questions:
        found = by_meaning(question, cards)
        print(f"Customer: {question}")
        print("Cards: " + ", ".join(f"{card.number}. {card.title}" for card in found))
        print(f"Answer: {answer(question, found)}\n")


if __name__ == "__main__":
    main()
