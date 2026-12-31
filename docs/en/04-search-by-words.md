# 4. Search by words

**English** · [Español](../es/04-buscar-por-palabras.md)

> **Problem:** the program has to find the card that covers the subject.\
> **Concept:** search by words, where rare words are worth more.

You can read the first half without knowing how to program. The code comes later.

## Counting words

A customer asks: *"¿Puedo pagar con transferencia?"* ("Can I pay by bank transfer?")

The program doesn't understand the question, but it can compare words. It counts how many it shares with each card, and brings the three that
share the most. The questions and the cards are in Spanish, so the words are too:

| Card | Shared words | Total |
|---|---|---|
| **12. Payment methods** | pagar (pay), con (with), transferencia (transfer) | **3** |
| 2. Exchanging a size or model | con (with) | 1 |

Card 12 wins, and it's the right one.

## The shirt

Now the shirt customer asks: *"Compré una camisa en oferta hace 3 días y me quedó grande. ¿La puedo cambiar?"* ("I bought a shirt on sale 3
days ago and it's too big. Can I exchange it?")

| Card | Shared words | Total |
|---|---|---|
| 2. Exchanging a size or model | cambiar (exchange), días (days), la (the, it), una (a), y (and) | **5** |
| **4. Products on sale**, the right one | oferta (sale), en (on), una (a) | 3 |

The wrong one wins. The right one comes seventh.

For a person, "oferta" is the key word. For the program it is worth the same as "y".

## The idea: rare words are worth more

If a word is in almost every card, it doesn't help to choose. If it is in few, it's a good clue.

So each word is worth **1 point shared among the cards that have it**:

| Word | It is in | Worth |
|---|---|---|
| la (the, it) | 20 cards | 1 ÷ 20 = 0.05 |
| y (and) | 13 cards | 1 ÷ 13 = 0.08 |
| oferta (sale) | 3 cards | 1 ÷ 3 = 0.33 |
| transferencia (transfer) | 1 card | 1 ÷ 1 = 1 |

Nobody wrote a list of important words. It comes from counting.

## Does it work?

We used the 12 questions from chapter 3:

| Search | First | Top 3 |
|---|---|---|
| The lazy one | 0 of 12 | 1 of 12 |
| Counting words | 3 of 12 | 6 of 12 |
| Rare words are worth more | 4 of 12 | 7 of 12 |

Both are much better than the lazy one. Between them there is a difference of a single question, and that can be luck.

This is how our four customers did with the last search:

| Customer | Right card | Did it come? |
|---|---|---|
| Shirt | 4 | No, it was fourth |
| Trousers | 2 | Yes, first |
| Lingerie | 5 | No |
| Shoes | 6 | Yes, second |

## Why it fails

**A number is misleading.** The shirt customer said "**3** days ago". The card about alterations says that they "take **3** working days". The 3
is in only two cards, so it is worth a lot, but it is about something else.

**The same idea, in other words.** The customer says "lencería" (lingerie) and the card says "ropa interior" (underwear). Another one asks how
much it costs to "acortar un jean" (shorten a pair of jeans), and the card says "el ruedo de los pantalones" (hemming trousers): they don't
share any word.

**And sometimes it's right by luck.** *"Vino el repartidor y yo no estaba, ¿y ahora?"* ("The delivery person came and I wasn't home. What
now?") brings the right card in second place, but they only share "el" (the), "no" (not) and "y" (and).

The program compares words. It doesn't know what they mean.

---

## The code

In the project's folder, type:

```bash
uv run python -m perfect_fit.words
```

You will see the 12 questions twice: first counting words, and then with rare words worth more.

Everything is in [`words.py`](../../src/perfect_fit/words.py). It has three parts.

**1. Separating the words,** in lower case and without punctuation:

```python
def split_words(text: str) -> set[str]:
    return set(re.findall(r"\w+", text.lower()))
```

`\w+` means "letters or numbers in a row". A `set` keeps each word only once, even if it is repeated.

**2. Counting.** `asked` are the words of the question, and `&` keeps only the ones on both sides:

```python
len(asked & card_words(card))
```

**3. Giving each word a value:**

```python
value = {word: 1 / max(1, sum(word in card for card in words)) for word in asked}
```

Let's follow "oferta":

1. `sum(...)` counts how many cards have it: 3.
2. `1 / 3` is 0.33. That is its value.
3. `max(1, ...)` avoids dividing by zero when no card has the word, like "camisa" (shirt) in the singular.

The points of a card are the sum of the values of the words it shares with the question. The program brings the three with the most points. A
card that shares no word never comes.

## Your turn

In `data/questions.toml`, find the question about the dryer ("secarropas") and change it to the word that the manual uses:

```toml
text = "¿Puedo meter la remera en la secadora?"
```

Run the program again. What happens with that question?

<details>
<summary>See the answer</summary>

Counting words, the card still doesn't come. With rare words worth more, it comes first: "secadora" is in a single card, so it is worth 1 whole
point. The score goes from 7 to 8 of 12 in the top 3, and from 4 to 5 first.

The search is the same: what changed was the question. In real life we can't ask customers to use the words of the manual.

Put `en el secarropas` back before you go on.

</details>

## In one sentence

Searching by words means adding points for each word that the question and the card share, and rare words are worth more.

## What is still open

For the program, "camisa" (shirt) and "camisas" (shirts) are two different words, as if they had nothing to do with each other. Can we make it
recognize them as the same one? That is the next chapter.
