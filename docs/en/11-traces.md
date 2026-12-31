# 11. Traces

**English** · [Español](../es/11-trazas.md)

> **Problem:** an answer is wrong, and we don't know which step failed.\
> **Concept:** writing down what goes into every step and what comes out. That record is called a trace.

You can read the first half without knowing how to program. The code comes later.

## Two wrong answers

**The shirt.** *"I bought a shirt on sale 3 days ago and it's too big. Can I exchange it?"* The assistant said yes. The manual says no, because it was
on sale.

**The shoes.** *"I bought some shoes 45 days ago and the sole came off. What can I do?"* With the instructions of chapter 7, the assistant answered
that nothing could be done any more. The manual says the opposite, because there are 60 days to make a claim.

For the customer, both are the same: a wrong answer. Do we fix them in the same way?

## The idea: writing down every step

Our assistant works in three steps:

1. **The search** picks three rules from the manual.
2. **The model** reads those rules and answers.
3. **The program** looks at the mark of chapter 10 and decides what the customer reads.

It's like a parcel that doesn't arrive. If somebody writes down, at every stop, what they received and what they handed over, we can see where it got
lost. A **trace** is that: the notes about a single question, from start to end.

## How to read it

We go step by step, looking for the first one that failed.

| | The shirt | The shoes |
|---|---|---|
| The rule that was needed | 4, products on sale | 6, factory faults |
| The ones that the search brought | 2, 11 and 17 | **6**, 2 and 18 |
| What the model did | It answered with rule 2 | It read "60 days", and said that 45 was too late |
| The first step that failed | **The search** | **The model** |

They are two different problems. With the shirt, changing the model's instructions wouldn't bring it rule 4. With the shoes, a better search wouldn't
change anything, because the right rule had already arrived.

**If the right rule didn't arrive, start with the search. If it arrived and the answer is wrong, look at the model.**

## What the customer doesn't see

The trousers show another case. *"I bought some trousers 20 days ago and they're too small. They're unused, with the tag and the receipt. Can I
exchange them?"* The customer read (translated from Spanish, like all the quotes in this chapter):

> I don't know. Please ask a shop assistant.

It looks as if the model couldn't answer. But the trace says something else. The model had written:

> I'm sorry, but you can't exchange the trousers, since more than 15 days have passed since the purchase.

It was right. The model got the mark wrong, and the program dropped the text. Without the trace, we would never have found out.

## Who reads the traces

For the test questions, the program can tell us by itself. Since chapter 3 we have the right rule for each one written down, so it only has to check
whether it arrived.

For a new customer's question we don't have that note. The trace keeps everything we need to understand what happened, but a person has to read it.

And a word of caution: traces keep what the customer wrote. Ours are made up. With real customers there may be names, phone numbers or identity card
numbers, and somebody has to decide who can see them and when they are deleted.

*One try per customer, with qwen2.5:7b. The answer about the shoes is the one of chapter 8. With the instructions of chapter 10, qwen got it right.*

---

## The code

You need Ollama open and the two models of chapter 7. In the project's folder, type:

```bash
uv run python -m perfect_fit.traces
```

It answers the four customers, and shows every step. This is how the shirt starts. The three rules are "changing the size or model", "online
purchases" and "second exchange":

```text
[search, 1.3 s]
  2. Cambio de talle o modelo
  11. Compras por internet
  17. Segundo cambio
```

And this is how it ends:

```text
-> card 4 didn't arrive: start with the search
```

Everything is in [`traces.py`](../../src/perfect_fit/traces.py). It has three parts.

**1. What we write down.** For every step we keep its name, what it received, what it returned and how long it took:

```python
class Step:
    name: str
    received: str
    returned: str
    seconds: float
```

**2. Writing while it answers.** `trace_answer` does the same as chapter 10, and adds a note after every step. This is the model's:

```python
start = perf_counter()
raw = ask(prompt)
steps.append(Step("model", prompt, raw, perf_counter() - start))
```

At the end, `save` adds a line to `results/traces.jsonl`. It is a text file with one trace per line, and the old ones aren't deleted.

**3. Where to start looking.** If we know which rule was the right one, the program checks whether it arrived:

```python
if right_card not in trace.cards:
    return f"card {right_card} didn't arrive: start with the search"
```

It has a limit: if Ollama stops halfway, that question leaves no trace.

## Optional: seeing them in Langfuse

A file is enough for four questions. For a thousand, it's better to have a page where we can search and click. [Langfuse](https://langfuse.com) is one
of them. There are others, such as [Laminar](https://laminar.sh).

In December 2026, Langfuse's free plan doesn't ask for a credit card, and it is more than enough for this tutorial. The questions, the rules and the
answers leave your computer and are stored on its servers.

1. Create an account at [cloud.langfuse.com](https://cloud.langfuse.com), a project and its keys.
2. Copy the file `.env.example` with the name `.env`, and fill in the keys. Don't share them with anybody.
3. If you chose the United States region, change the address too.

Then type:

```bash
uv run --env-file .env python -m perfect_fit.langfuse_traces
```

The four customers appear in the *Tracing* section:

![A list with the four questions and what each customer read](../images/langfuse-list.png)

When we open the shirt, we see the steps, and what the search brought. Rule 4 is missing:

![The trace of the shirt: the search brought rules 2, 11 and 17](../images/langfuse-search.png)

We also see where the time goes: of 11.59 seconds, 9.84 are the model's.

One detail, if you open the `model` step: the *Formatted* view showed us rule 17 as if it were 12. The saved text was right. The page takes it for a
list, and numbers it again.

The code is in its own file, [`langfuse_traces.py`](../../src/perfect_fit/langfuse_traces.py). It wraps every step, to write down when it starts and
when it ends.

## Your turn

Rule 8 says: *"Hemming trousers is free. Other alterations cost 40,000 guaraníes."* Ask the assistant how much it costs to shorten a pair of jeans,
and read the trace:

```bash
uv run python -m perfect_fit.traces "¿Cuánto me cobran por acortar un jean?"
```

Is the answer right? If it isn't, which step failed first?

<details>
<summary>See the answer</summary>

In our single try, qwen answered: *"They charge 40,000 guaraníes to shorten a pair of jeans."* It's wrong, because it's free.

The search did its job: it brought rule 8, and in first place. The one that failed was the model. Hemming a pair of trousers is shortening them, and
jeans are trousers, but it didn't make the connection.

Look at the mark too: it says `true`. And that is right, because the rule answers the question. The mark doesn't warn us that the answer is false.

</details>

## In one sentence

A trace keeps what went into every step and what came out, so that we can find the first one that failed.

## What is still open

With the jeans, the model failed even though it had the right rule. Is it because of our instructions, or because qwen is a small model? To find out,
we have to give several models the same test. That is the next chapter.
