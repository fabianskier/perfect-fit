# 6. Embeddings

**English** · [Español](../es/06-embeddings.md)

> **Problem:** the customer and the manual say the same thing with different words.\
> **Concept:** embeddings, turning texts into numbers to compare what they mean.

You can read the first half without knowing how to program. The code comes later.

## The jeans

> **Customer:** ¿Cuánto me cobran por **acortar un jean**? ("How much do you charge to shorten a pair of jeans?")
>
> **Card 8, "Alterations":** El **ruedo de los pantalones** es gratis... ("Hemming trousers is free...")

They are about the same thing, but they don't share a single word. Cutting the endings doesn't help either: "jean" and "pantalón" (trousers)
don't look alike at all.

## The idea: a map

On a map, every city has its coordinates. With those numbers we can tell which cities are close, without looking at the map.

An **embedding** does something like that with texts. A model reads a text and returns a list of numbers, which is its place on the map. By
reading a huge number of texts, the model learned to put the ones about the same thing close together.

An ordinary map uses 2 numbers. The model we use, `embeddinggemma`, uses 768. It is free and runs on your computer.

To search, we place the 30 cards and the question on the map, and bring the three closest cards. This is what happened with the jeans. A higher
number means closer:

| Card | Closeness |
|---|---|
| **8. Alterations**, the right one | **0.478** |
| 19. Personalized clothes | 0.273 |
| 2. Exchanging a size or model | 0.269 |

## Does it work?

The same 12 questions:

| Search | First | Top 3 |
|---|---|---|
| The lazy one | 0 of 12 | 1 of 12 |
| Exact words, rare ones are worth more | 4 of 12 | 7 of 12 |
| Stems, rare ones are worth more | 5 of 12 | 8 of 12 |
| Embeddings | **10 of 12** | **11 of 12** |

It is the biggest improvement so far. Still, these are only 12 questions: with others, the score can change.

This is how our four customers did:

| Customer | Right card | Stems | Embeddings |
|---|---|---|---|
| Shirt | 4 | Fourth | Fifth |
| Trousers | 2 | First | First |
| Lingerie | 5 | Didn't come | **Second** |
| Shoes | 6 | First | First |

The lingerie finally shows up: for the model, "lencería" (lingerie) and "ropa interior" (underwear) are close.

## What still fails

**The shirt on sale got worse.** The customer asks: *"I bought a shirt **on sale** 3 days ago and it's too big. Can I exchange it?"* The general
rule about exchanges wins. Almost the whole question is about exchanging a piece of clothing, and "on sale" is only a detail. But that detail
changes the answer: products on sale can't be exchanged.

**There is always a closest card.** We asked *"¿Venden bicicletas?"* (do you sell bicycles?). The manual says nothing about bicycles, but the
search brought three cards anyway: complaints, underwear and opening hours. Being the closest card doesn't mean having the answer.

---

## The code

First install [Ollama](https://ollama.com/download), a free program to use models on your computer, and leave it open. Then download the model.
It takes about 620 MB, and you only download it once:

```bash
ollama pull embeddinggemma
```

In the project's folder, type:

```bash
uv run python -m perfect_fit.embeddings
```

You will see the 12 questions and the result.

Everything is in [`embeddings.py`](../../src/perfect_fit/embeddings.py). It has three parts.

**1. Placing a text on the map.** A text goes in and 768 numbers come out:

```python
@cache
def embed(text: str) -> Vector:
    return ollama.embed(model="embeddinggemma", input=text, truncate=False).embeddings[0]
```

- `@cache` remembers what was already calculated. This way, every card goes through the model only once, and not once per question.
- `truncate=False` makes the program stop with an error if the text is too long, instead of silently cutting it.

**2. Measuring closeness.** It multiplies the numbers in pairs and adds everything up:

```python
def closeness(one: Vector, other: Vector) -> float:
    return sum(a * b for a, b in zip(one, other, strict=True))
```

Let's follow an example with a map of 2 numbers:

1. One text is at `[0.6, 0.8]` and another one at `[0.8, 0.6]`.
2. We multiply in pairs: 0.6 × 0.8 = 0.48 and 0.8 × 0.6 = 0.48.
3. We add them up: 0.96. They are close.

This measure is called **cosine similarity**.

**3. Searching.** It measures how close the question is to every card and brings the best three, with `best_three`, from chapter 4:

```python
def by_meaning(question: str, cards: list[Card], embed: Callable[[str], Vector] = embed) -> list[Card]:
    asked = embed(f"task: search result | query: {question}")
    points = [closeness(asked, embed(f"title: {card.title} | text: {card.text}")) for card in cards]
    return best_three(points, cards)
```

`task: search result...` and `title: ...` are the format that
[the model's documentation](https://ai.google.dev/gemma/docs/embeddinggemma/model_card) asks for: one for questions and another one for
documents.

## Your turn

This command measures how close two texts are:

```bash
uv run python -c "from perfect_fit.embeddings import closeness, embed; print(closeness(embed('lencería'), embed('ropa interior')))"
```

Try `lencería` with `lingerie` too, which is the same word in English, and `lencería` with `horario` (opening hours). What do you notice?

<details>
<summary>See the answer</summary>

This is what we got:

| Texts | Closeness |
|---|---|
| lencería, lingerie | 0.788 |
| lencería, ropa interior (underwear) | 0.678 |
| lencería, horario (opening hours) | 0.502 |

- **It works across languages.** The closest pair has one word in Spanish and one in English. The model was trained with texts in more than 100
  languages, and they are all on the same map.
- **The number alone doesn't say much.** "Lencería" and "horario" have nothing to do with each other, and they get 0.502. That doesn't mean that
  they are 50% alike. The number is for comparing: "ropa interior" is closer to "lencería" than "horario" is.

</details>

## In one sentence

An embedding turns a text into numbers, and texts about the same thing end up close even when they use different words.

## What is still open

We now have a search that almost always brings the right card among the first three. But the customer doesn't want three cards: they want an
answer. Somebody has to read them and reply. That is the next chapter.
