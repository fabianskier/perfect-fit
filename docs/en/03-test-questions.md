# 3. Test questions

**English** · [Español](../es/03-preguntas-de-prueba.md)

> **Problem:** how do we know if the search finds the right card?\
> **Concept:** test questions, and checking if the right card came in the top 3.

You can read the first half without knowing how to program. The code comes later.

## The new employee

The store hires someone to look after the card index. A customer asks, and that person brings the cards that cover the subject. How do we know
if they do it well?

We ask them questions **whose right card we already know**:

> **Question:** The delivery person came and I wasn't home. What now?\
> **Right card:** number 22, "Nobody receives the order"

If they bring card 22, they got it right. We do the same with a search.

## Twelve questions

We wrote 12. They are in Spanish, like the manual; here they are translated. The first ones are from our four customers:

| Customer | Right card |
|---|---|
| **Shirt** on sale, too big | 4. Products on sale |
| **Trousers**, 20 days ago, too small | 2. Exchanging a size or model |
| **Lingerie**, didn't like it | 5. Underwear and swimwear |
| **Shoes**, the sole came off | 6. Factory faults |

The other eight aren't all equally hard:

- **Two use the words of the manual.** *"Does the gift card expire?"*
- **Four use other words.** For the dryer, the customer says "secarropas" and the manual says "secadora".
- **Two have a similar card that can confuse the search.** *"I already exchanged the shirt once and the new one doesn't fit either. Can I
  exchange it again?"* Card 2 is about exchanges, but the right one is 17, "Second exchange".

We wrote them **before** building the search. If we wrote them afterwards, it would be easy to choose, without noticing, the ones it already
gets right.

## First, or in the top 3

The search will bring three cards, from the one it thinks is best to the worst. We check two things:

- **First:** did the right card come in first place?
- **Top 3:** did it come in any of the three places?

The **top 3** matters most. The AI will read all three cards. If the right one is there, it can answer well. If it isn't, the AI has nowhere to
get the answer from.

Why not bring ten? Because we would be getting close to giving it the whole manual again, and in chapter 2 we saw qwen get confused that way.

## The lazy search

We don't have a search yet, so we tried the questions with one that cheats. It doesn't read the question: **it always brings cards 1, 2 and
3**.

| Customer | Right card | Did it come? |
|---|---|---|
| Shirt | 4 | No |
| Trousers | 2 | Yes, in second place |
| Lingerie | 5 | No |
| Shoes | 6 | No |

With the 12 questions: **first, 0 of 12. Top 3, 1 of 12.**

It got one right by chance. With a single question, the one about the trousers, we would have thought that it works. **One right answer proves
nothing.**

And now we have a score to compare with: a real search has to get much more than 1 of 12.

*Twelve questions are few. They are enough to see big differences, not to promise how it will do with any customer.*

---

## The code

In the project's folder, type:

```bash
uv run python -m perfect_fit.questions
```

You will see one line per question. These are two of them, and the result at the end:

```text
2  card 2   Compré un pantalón hace 20 días y me quedó chico. Está sin uso, con la etiqueta y la factura. ¿Lo puedo cambiar?
-  card 12  ¿Puedo pagar con transferencia?

First: 0 of 12
In the top 3: 1 of 12
```

The number on the left is the place where the right card came. The dash means that it didn't come.

Everything is in [`questions.py`](../../src/perfect_fit/questions.py). It has three parts.

**1. The questions.** They are written by hand in [`questions.toml`](../../data/questions.toml), with the number of their right card:

```toml
[[questions]]
text = "Vino el repartidor y yo no estaba, ¿y ahora?"
card = 22
```

**2. The lazy search.** It receives the question and the cards that are valid today, and returns the first three:

```python
def always_the_same(question: str, cards: list[Card]) -> list[Card]:
    return cards[:3]
```

**3. The place of the right card:**

```python
def find_position(question: Question, found: list[Card]) -> int | None:
    for position, card in enumerate(found, start=1):
        if card.number == question.card:
            return position
    return None
```

Let's follow the trousers customer. Their right card is number 2:

1. The search brings cards 1, 2 and 3.
2. Card 1 is in place 1. That isn't it.
3. Card 2 is in place 2. That's the one: it returns `2`.

With the lingerie, it looks at all three, doesn't find card 5, and returns `None`, "nothing".

At the end, the program counts how many came first and how many came in any place.

## Your turn

In `questions.py`, make the lazy search bring the **last** three cards. Change `cards[:3]` to:

```python
return cards[-3:]
```

Run the program again. Does it get a better score? Is it a better search?

<details>
<summary>See the answer</summary>

`First: 0 of 12` and `In the top 3: 2 of 12`. Now it always brings cards 28, 29 and 30, and it gets the dryer and the boots right. It no longer
gets the trousers.

Its score doubled, but it isn't better: it still doesn't read the question. With so few questions, going from 1 to 2 can be luck.

Put `cards[:3]` back before you go on.

</details>

## In one sentence

Before building the search, we write questions whose right card we know, and count how many times it brings that card in the top 3.

## What is still open

We can measure now, but the search doesn't even read the question. How does a program find the card that covers the subject? That is the next
chapter.
