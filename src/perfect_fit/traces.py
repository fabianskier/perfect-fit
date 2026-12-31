"""Chapter 11: writes down every step of an answer, so that we can see which one failed.
It needs Ollama running and the two models of chapter 7.

Run it with: uv run python -m perfect_fit.traces "¿Puedo pagar con transferencia?"
Without a question, it answers the four customers. The traces are saved in results/traces.jsonl, one per line.
"""

import json
import sys
from collections.abc import Callable
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from time import perf_counter

from perfect_fit.answers import write_prompt
from perfect_fit.cards import Card, load_cards
from perfect_fit.embeddings import by_meaning
from perfect_fit.questions import Search, load_questions
from perfect_fit.structured import ask_model, read_reply

type Ask = Callable[[str], str]

FILE = Path("results/traces.jsonl")


@dataclass(frozen=True, slots=True)
class Step:
    name: str
    received: str
    returned: str
    seconds: float


@dataclass(frozen=True, slots=True)
class Trace:
    at: str
    question: str
    cards: list[int]
    steps: list[Step]


def trace_answer(question: str, cards: list[Card], search: Search = by_meaning, ask: Ask = ask_model) -> Trace:
    """Does the same as chapter 10, and keeps what came in and what came out of every step."""
    at = datetime.now(UTC).isoformat(timespec="seconds")

    start = perf_counter()
    found = search(question, cards)
    titles = "\n".join(f"{card.number}. {card.title}" for card in found)
    steps = [Step("search", question, titles, perf_counter() - start)]

    prompt = write_prompt(question, found)
    start = perf_counter()
    raw = ask(prompt)
    steps.append(Step("model", prompt, raw, perf_counter() - start))

    start = perf_counter()
    result = read_reply(raw)
    steps.append(Step("program", raw, f"{result.outcome}: {result.text}", perf_counter() - start))

    return Trace(at, question, [card.number for card in found], steps)


def save(trace: Trace, file: Path) -> None:
    """Adds one line at the end. The traces that were already there stay."""
    file.parent.mkdir(exist_ok=True)
    with file.open("a", encoding="utf-8") as lines:
        lines.write(json.dumps(asdict(trace), ensure_ascii=False) + "\n")


def check_search(trace: Trace, right_card: int | None) -> str:
    """Only the test questions have a right card. For the others, a person has to read the trace."""
    if right_card is None:
        return "nobody wrote down the right card: read the trace"
    if right_card not in trace.cards:
        return f"card {right_card} didn't arrive: start with the search"
    return f"card {right_card} arrived: if the answer is wrong, look at the model"


def write_trace(trace: Trace) -> str:
    lines = [f"Customer: {trace.question}"]
    for step in trace.steps:
        lines.append(f"[{step.name}, {step.seconds:.1f} s]")
        lines += [f"  {line}" for line in step.returned.splitlines()]
    return "\n".join(lines)


def main() -> None:
    folder = Path("data")
    cards = [card for card in load_cards(folder) if card.in_force]
    tests = load_questions(folder)
    right_cards = {test.text: test.card for test in tests}
    for question in sys.argv[1:] or [test.text for test in tests[:4]]:
        trace = trace_answer(question, cards)
        save(trace, FILE)
        print(f"{write_trace(trace)}\n-> {check_search(trace, right_cards.get(question))}\n", flush=True)


if __name__ == "__main__":
    main()
