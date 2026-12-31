"""Chapter 11, optional part: the same traces, in Langfuse. It needs an account and a .env file, like .env.example.

Run it with: uv run --env-file .env python -m perfect_fit.langfuse_traces
"""

import sys
from pathlib import Path

from langfuse import Langfuse, get_client

from perfect_fit.answers import MODEL
from perfect_fit.cards import Card, load_cards
from perfect_fit.embeddings import by_meaning
from perfect_fit.questions import Search, load_questions
from perfect_fit.structured import ask_model
from perfect_fit.traces import FILE, Ask, Trace, save, trace_answer


def watch_answer(
    langfuse: Langfuse, question: str, cards: list[Card], search: Search = by_meaning, ask: Ask = ask_model
) -> Trace:
    """Wraps the search and the model, so that Langfuse sees each step while it happens."""

    def watched_search(question: str, cards: list[Card]) -> list[Card]:
        with langfuse.start_as_current_observation(name="search", as_type="retriever", input=question) as step:
            found = search(question, cards)
            step.update(output=[f"{card.number}. {card.title}" for card in found])
            return found

    def watched_ask(prompt: str) -> str:
        with langfuse.start_as_current_observation(
            name="model", as_type="generation", model=MODEL, input=prompt
        ) as step:
            raw = ask(prompt)
            step.update(output=raw)
            return raw

    with langfuse.start_as_current_observation(name="answer", as_type="span", input=question) as whole:
        trace = trace_answer(question, cards, watched_search, watched_ask)
        whole.update(output=trace.steps[-1].returned)
    return trace


def main() -> None:
    langfuse = get_client()
    if not langfuse.auth_check():
        raise SystemExit("Langfuse didn't accept the keys: check .env")
    folder = Path("data")
    cards = [card for card in load_cards(folder) if card.in_force]
    for question in sys.argv[1:] or [test.text for test in load_questions(folder)[:4]]:
        save(watch_answer(langfuse, question, cards), FILE)
        print(f"Sent: {question}", flush=True)
    langfuse.flush()


if __name__ == "__main__":
    main()
