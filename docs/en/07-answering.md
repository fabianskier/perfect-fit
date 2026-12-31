# 7. Answering

**English** · [Español](../es/07-contestar.md)

> **Problem:** the search brings three cards, but the customer wants an answer.\
> **Concept:** the prompt, the text we give the model so that it answers by reading.

You can read the first half without knowing how to program. The code comes later.

## Putting the pieces together

In chapter 1 we saw the three steps of a RAG: search, hand over and answer. We already know how to search. Now we hand a model the three cards
and the question, all in a single text. The store's manual is in Spanish, so the text is too:

```text
Reglas de la tienda:
2. Cambio de talle o modelo
Una prenda o un calzado se puede cambiar por otro talle o modelo dentro de los 15 días...

3. Devolución del dinero
El dinero se devuelve solo dentro de los 5 días...

7. Regalos
Quien recibe un regalo puede cambiarlo sin factura...

Pregunta del cliente: Compré un pantalón hace 20 días y me quedó chico...
```

It has the store's rules (exchanging a size, getting the money back, gifts) and, at the end, the customer's question about the trousers.

The text that a model receives is called a **prompt**. We also give it instructions, which are always the same:

> Use only the store's rules that we give you. Don't add anything that they don't say. If the rules don't answer the question, say that you don't
> know.

## Why not give it everything?

A model can read a limited amount of text at a time. That limit is called the **context window**, and it is measured in tokens, the little pieces
of text from chapter 2. We set it to 4,096.

The whole manual takes about 1,600 tokens, so it would fit. But we already saw that qwen got confused with the whole manual. With the instructions
and three cards, it reads fewer than 300.

## Does it work?

This is what qwen2.5:7b, the free model, answered to our four customers. The answers are translated from Spanish:

| Customer | Did the right card arrive? | qwen's answer | |
|---|---|---|---|
| **Shirt** on sale, 3 days ago, too big | No | "Yes, you can exchange the shirt because you are within 15 days of the purchase..." | ❌ |
| **Trousers**, 20 days ago, too small | Yes | "You can't exchange them because more than 15 days have passed since the purchase." | ✅ |
| **Lingerie**, 4 days ago, didn't like it | Yes | "You can't exchange it because the rule says that underwear can't be exchanged or returned..." | ✅ |
| **Shoes**, 45 days ago, the sole came off | Yes | "...you can make a claim within 60 days of the purchase. As 45 days have already passed, we can't help you..." | ❌ |

Two right and two wrong. But the two wrong ones failed for different reasons.

## Two ways to fail

**The shirt: the search failed.** The rule about products on sale never arrived. The model read what it had correctly, and it couldn't know that
something was missing. That is why it sounded so sure.

To check it, we gave it that card by hand. It answered: *"No, products on sale can't be exchanged or returned, unless they have a manufacturing
defect."* Correct.

**The shoes: the reading failed.** The right card came first. But the model wrote that the limit is 60 days and, in the next sentence, that 45 days
is too late.

**Before fixing an answer, we need to know which step failed.** If the search failed, changing the model doesn't help. If the reading failed,
changing the search doesn't either.

## What about another model?

We gave the same cards and the same instructions to two other models. Gemma, from Google, is free, but bigger than qwen. Haiku is paid: the five
answers cost US$ 0.0007 in total.

| | qwen2.5:7b | gemma4:12b | Claude Haiku 5.5 |
|---|---|---|---|
| Shirt | ❌ | ❌ | ❌ |
| Trousers | ✅ | ✅ | ✅ |
| Lingerie | ✅ | ✅ | ✅ |
| Shoes | ❌ | ✅ | ✅ |
| "Do you sell bicycles?" | ❌ | ✅ | ✅ |

The other two read the rule about the shoes correctly. **All three failed with the shirt:** no model can read a rule that it didn't receive.

## Saying "I don't know"

The manual says nothing about bicycles. The right thing is to say that the rules don't tell:

> **qwen:** No, at Perfect Fit we don't sell bicycles.
>
> **Gemma:** I don't know.
>
> **Haiku:** I don't know. The rules I have only talk about complaints, underwear and swimwear, and opening hours...

qwen's answer sounds reasonable, but no rule says so: it made it up. The instructions asked for something else, and it didn't follow them. **An
instruction is a request, not a guarantee.**

*One try per answer, read by the AI assistant that helped to write this tutorial and reviewed by a person. It is an example, not a
measurement.*

---

## The code

You need Ollama open, as in chapter 6, and a second model, the one that writes. It takes 4.7 GB, and you only download it once:

```bash
ollama pull qwen2.5:7b
```

In the project's folder, type:

```bash
uv run python -m perfect_fit.answers
```

You will see the four customers, the cards that were found and the answer. It can take a while, depending on your computer. You can also ask your
own question:

```bash
uv run python -m perfect_fit.answers "¿Puedo pagar con transferencia?"
```

That one means "can I pay by bank transfer?". Everything is in [`answers.py`](../../src/perfect_fit/answers.py). It has three parts.

**1. Searching.** It is the search of chapter 6:

```python
found = by_meaning(question, cards)
```

**2. Writing the prompt.** It puts the cards one below the other and adds the question at the end:

```python
def write_prompt(question: str, cards: list[Card]) -> str:
    rules = "\n\n".join(f"{card.number}. {card.title}\n{card.text}" for card in cards)
    return f"Reglas de la tienda:\n{rules}\n\nPregunta del cliente: {question}"
```

`\n` is a line break.

**3. Asking the model:**

```python
response = ollama.chat(
    model=MODEL,
    messages=[{"role": "system", "content": INSTRUCTIONS}, {"role": "user", "content": prompt}],
    options={"temperature": 0, "num_ctx": 4096},
)
```

- `system` has the instructions, always the same. `user` is what changes with every question.
- `temperature: 0` asks it to always pick the most likely words, so that the answer changes as little as possible.
- `num_ctx` is the context window.

## Your turn

Ask these two questions: "can a shirt on sale be exchanged?" and "how much do you charge to shorten a pair of jeans?". Look at the cards first,
and then at the answer:

```bash
uv run python -m perfect_fit.answers "¿Se puede cambiar una camisa en oferta?" "¿Cuánto me cobran por acortar un jean?"
```

Card 4 says that products on sale can't be exchanged. Card 8 says that hemming trousers is free and that other alterations cost 40,000 guaraníes.
Which answer is right? If one is wrong, which step failed?

<details>
<summary>See the answer</summary>

This is what we got, translated. Yours can be a little different:

- **The shirt:** "No, a shirt on sale can't be exchanged or returned, unless it has a manufacturing defect." That's right. In a shorter question,
  "on sale" weighs more, and card 4 comes second.
- **The jeans:** "According to rule 8, shortening trousers costs 40,000 guaraníes." That's wrong: shortening trousers is hemming them, and it's
  free. Card 8 came first, so the search did its job. The reading failed.

</details>

## In one sentence

A RAG answers with what it found: if the rule is missing or the model misreads it, the answer is wrong, even if it sounds sure.

## What is still open

We now have a complete RAG. But to know if it answers well, we read every answer and graded it with the manual next to us. What does an answer have
to say to be right, and what must it not say? That is how part 2 begins, in the next chapter.
