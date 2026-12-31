# 2. Preparing the information

**English** · [Español](../es/02-preparar-la-informacion.md)

> **Problem:** the manual has 30 rules, and the customer needs one.\
> **Concept:** chunks, cutting the information into cards that make sense on their own.

You can read the first half without knowing how to program. The code comes later.

## What if we give it the whole manual?

It looks like the easiest way. We tried it with our four customers: we gave both models the 30 rules together, instead of a single one.

The lingerie customer asked if she could exchange a set bought 4 days ago. qwen, the free model, answered:

> **AI:** Yes, you can exchange the lingerie set because it is still within the period of 15 days from the purchase...

**It's false.** Rule 5 says that underwear can't be exchanged. The answer was in the manual, but the AI used the general rule of 15 days and
missed the exception. In chapter 1, with only that rule in front of it, it had correctly said that there was no exchange.

| Completely right answers, out of 4 | With one rule | With the whole manual |
|---|---|---|
| qwen2.5:7b, free | 1 | 1, and one was completely wrong |
| Claude Haiku 5.5, paid | 2 | 3 |

The paid model did well with the whole manual. **With a good model and little information, you may not need a RAG.**

Besides, reading has a cost. Paid models charge for every small piece of text they read, called a **token**. With one rule, qwen read about 140.
With the whole manual, about 1,600. With thousands of pages it would be expensive, and they may not even fit.

*One try per answer. It is an example, not a measurement.*

## The idea: a library card index

Instead of the whole book, we give it the card that covers the subject. Each card is called a **chunk**.

Where do we cut? Let's try cutting every 200 characters. The lingerie rule is split in two. The manual is in Spanish; this is a translation:

> **Piece 5:** ...Underwear, socks and swimw
>
> **Piece 6:** ear can't be exchanged or returned, unless they have a factory fault...

The first one doesn't say what happens with underwear. The second one no longer mentions it. Neither is enough to answer. Cutting this way
splits 21 of the 30 rules.

Now let's cut by rule:

> **5. Underwear and swimwear.** Underwear, socks and swimwear can't be exchanged or returned, unless they have a factory fault.

It makes sense on its own. **Cut where the idea changes, not where the space runs out.**

## A label for each card

Rule 2 is in both manuals, and the texts are almost the same:

| Card | What it says | Valid today? |
|---|---|---|
| 2023 manual, rule 2 | Exchanges within **30 days** | No |
| 2025 manual, rule 2 | Exchanges within **15 days** | Yes |

You can't tell which one is valid by reading them. That is why each card has a label: which manual it comes from, its number, its title, and
whether it is valid today. That data is called **metadata**.

A person decides whether a manual is valid. The AI never does.

## Does it have to be a PDF?

No. A RAG needs **text**, and it doesn't matter where it comes from: a PDF, a web page, a Word file or a database. Our manual is already text, so
we skip that step.

---

## The code

You need [uv](https://docs.astral.sh/uv/getting-started/installation/), a program that installs Python and everything else. Download this
project, open a terminal in its folder, and type:

```bash
uv run python -m perfect_fit.cards
```

You will see `38 cards: 30 in force and 8 old`, and then the list. "In force" means valid today. The titles are in Spanish, like the manuals.
To follow along, there is a translation of [the 2025 manual](../../data/manual-2025.en.md) and of [the 2023 one](../../data/manual-2023.en.md).
It is only for reading: the program uses the ones in Spanish.

Everything is in [`cards.py`](../../src/perfect_fit/cards.py). It has three parts.

**1. The card:**

```python
class Card:
    manual: int
    number: int
    title: str
    text: str
    in_force: bool
```

**2. Who decides whether it is valid.** It is written by hand in [`manuals.toml`](../../data/manuals.toml):

```toml
[[manuals]]
year = 2023
file = "manual-2023.md"
in_force = false
```

**3. The cut.** In the manual, every rule starts with `## `:

```python
for rule in manual.split("\n## ")[1:]:
    heading, _, body = rule.partition("\n")
    number, _, title = heading.partition(". ")
    text = " ".join(body.split())
```

Let's follow the lingerie rule:

1. `split` cuts before every title. The `[1:]` drops the introduction, which isn't a rule.
2. The first `partition` separates the first line, `5. Ropa interior y trajes de baño`, from the rest.
3. The second one separates the number, `5`, from the title.
4. The last line joins the lines of the rule into a single text.

This is the finished card:

```python
Card(
    manual=2025,
    number=5,
    title="Ropa interior y trajes de baño",
    text="La ropa interior, las medias y los trajes de baño no se cambian ni se devuelven, salvo que tengan una falla de fábrica.",
    in_force=True,
)
```

## Your turn

Add a rule at the end of `data/manual-2025.md`. It says that customers can park for free for one hour:

```text

## 31. Estacionamiento
Los clientes pueden estacionar gratis durante una hora.
```

Run the program again. How many cards are there now? How many are valid?

<details>
<summary>See the answer</summary>

`39 cards: 31 in force and 8 old`. The new card is valid because it is in the 2025 manual. You didn't have to touch the code.

Delete the rule before you go on, so that the next chapters give you the same results.

</details>

## In one sentence

Before searching, we cut the information into cards that make sense on their own, and write on each one where it comes from and whether it is
valid today.

## What is still open

We have 38 cards, but we still choose by hand which one to give the AI. We are going to build a search. And before building it, there is another
question to answer: how will we know if it finds the right card? That is the next chapter.
