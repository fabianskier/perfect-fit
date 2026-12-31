# 5. Word stems

**English** · [Español](../es/05-la-raiz-de-las-palabras.md)

> **Problem:** for the program, "llegó" (arrived) and "llega" (arrives) are two different words.\
> **Concept:** stemming, comparing the stems of the words.

You can read the first half without knowing how to program. The code comes later.

## The package that didn't arrive

> **Customer:** Hace tres semanas que espero mi compra y no **llegó** nada. ("I've been waiting three weeks for my purchase and nothing has
> arrived.")
>
> **Card 23, "Lost package":** Si el pedido no **llega** en 10 días hábiles, se considera perdido... ("If the order doesn't arrive within 10
> working days, it is considered lost...")

They are about the same thing. But the search of chapter 4 compares exact words, and "llegó" isn't equal to "llega". The right card came in
place 24, out of 30.

## The idea: cutting the ending

We cut the ending of every word, in the question and in the cards, and compare what is left:

| Words | What is left |
|---|---|
| llegó, llega (arrived, arrives) | lleg |
| camisa, camisas (shirt, shirts) | camis |
| pagar, paga, pago (to pay, pays, payment) | pag |

What is left is called a **stem**, and cutting this way is called **stemming**.

There is no need to write the rules by hand. We use [Snowball](https://snowballstem.org/), a free library that already has them for Spanish and
other languages.

## Does it work?

The same 12 questions:

| Search | First | Top 3 |
|---|---|---|
| The lazy one | 0 of 12 | 1 of 12 |
| Exact words, rare ones are worth more | 4 of 12 | 7 of 12 |
| Stems, rare ones are worth more | 5 of 12 | 8 of 12 |

The lost package went from place 24 to third.

This is how our four customers did:

| Customer | Right card | Exact words | Stems |
|---|---|---|---|
| Shirt | 4 | Fourth | Fourth |
| Trousers | 2 | First | First |
| Lingerie | 5 | Didn't come | Didn't come |
| Shoes | 6 | Second | **First** |

The shoes improved because the customer says "se **despegó** la suela" (the sole came off) and the card says "una suela **despegada**" (a sole
that has come off).

## What it breaks

Cutting words also creates matches that confuse the search.

**"Camisa" and "camisas" (shirt, shirts).** A customer says: *"I already exchanged the shirt once and the new one doesn't fit either. Can I
exchange it again?"* Now "camisa" matches "camisas", which is in the size guide. That card comes first, and the right one drops from second place
to third.

**"Hace" and "hacen" (ago, are made).** The customer with the shirt on sale says "**hace** 3 días" (3 days ago). The card about complaints says
"los reclamos se **hacen** en la tienda" (complaints are made at the store). Both become "hac", and complaints move to first place.

**"Casa" and "caso" (house, case).** Both become "cas", although they have nothing to do with each other.

In total, we gained one question in the top 3. With 12 questions, that can be luck. **A change that improves one question can make another one
worse. That is why we try them all every time.**

---

## The code

In the project's folder, type:

```bash
uv run python -m perfect_fit.stems
```

The first time, `uv` installs Snowball on its own. You will see the 12 questions and the result.

Everything is in [`stems.py`](../../src/perfect_fit/stems.py). It has two parts.

**1. Cutting the words:**

```python
SPANISH = snowballstemmer.stemmer("spanish")


def split_stems(text: str) -> set[str]:
    return {SPANISH.stemWord(word) for word in split_words(text)}
```

Let's follow "no **llegó** nada" (nothing arrived):

1. `split_words`, from chapter 4, separates the words: `no`, `llegó`, `nada`.
2. `stemWord` cuts the ending of each one. `llegó` becomes `lleg`.

**2. Searching.** It is the search of chapter 4, but we tell it to separate the words with `split_stems`:

```python
def by_stems(question: str, cards: list[Card]) -> list[Card]:
    return rare_words(question, cards, split_stems)
```

The question and the cards are cut in the same way. If we only cut the question, `lleg` would never be equal to `llega`.

## Your turn

This command shows the stem of two words. If only one appears, they are the same word for the search:

```bash
uv run python -c "from perfect_fit.stems import split_stems; print(split_stems('camisa camisas'))"
```

Try it with `casa caso` (house, case) and with `jean pantalón` (jeans, trousers) too. Which ones does it join? Is that right?

<details>
<summary>See the answer</summary>

- `camisa camisas` gives a single stem, `camis`. That's right: they are the same word.
- `casa caso` gives a single one, `cas`. That's wrong: they are different things.
- `jean pantalón` gives two, `jean` and `pantalon`. Jeans are trousers, but the words don't look alike, so cutting them doesn't help.

The program looks at how words are written, not at what they mean.

</details>

## In one sentence

Stemming cuts the ending of words so that "llegó" and "llega" match, and sometimes it joins words that have nothing to do with each other.

## What is still open

"Lencería" (lingerie) and "ropa interior" (underwear) mean almost the same, but they don't have a single stem in common. We need a search that
compares what words mean. That is the next chapter.
