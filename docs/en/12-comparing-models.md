# 12. Comparing models

**English** · [Español](../es/12-comparar-modelos.md)

> **Problem:** the model received the right rule and answered wrong. Is it the model's fault, or our instructions'?\
> **Concept:** giving several models the same test, and changing only the model.

You can read the first half without knowing how to program. The code comes later.

## The jeans, again

These are translated from Spanish, like all the quotes in this chapter:

> **Customer:** How much do you charge to shorten a pair of jeans?\
> **Rule 8:** Hemming trousers is free. Other alterations cost 40,000 guaraníes.\
> **qwen:** They charge 40,000 guaraníes to shorten a pair of jeans.

In chapter 11, the trace showed that rule 8 had arrived. So there are two suspects:

- **The instructions.** Maybe we didn't explain well what to do. We would fix it by writing them better.
- **The model.** Maybe it doesn't connect "shortening jeans" with "hemming trousers". We would fix it by using another one.

## The idea: the same recipe, another cook

A recipe goes wrong. Is it the recipe or the cook? You give it to other cooks, without changing anything. If it works for the others, the recipe can
be followed. If it goes wrong for everybody, you suspect the recipe.

Here the recipe is what we give them: the instructions and the three rules. The cooks are the models.

## Four models, 16 questions

We used the 16 questions of chapter 8, the instructions of chapter 10 and the same rules for all of them. Then we gave the grades, as in chapter 8:

| Model | Right | Half right | Wrong | Where it runs |
|---|---|---|---|---|
| qwen2.5:7b | 10 | 3 | 3 | On your computer |
| gemma4:12b | 15 | 0 | 1 | On your computer |
| Claude Haiku 5.5 | 13 | 2 | 1 | On Anthropic's servers |
| Claude Sonnet 5.6 | 15 | 0 | 1 | On Anthropic's servers |

The table says how many times each one failed. To know why, we have to look question by question.

## If only one fails

This is what the other three answered about the jeans:

> **gemma:** Hemming trousers is free. The alteration takes 3 working days, and the garment can no longer be exchanged.

> **Haiku:** Hemming trousers is free, so shortening a pair of jeans has no cost. Other alterations cost 40,000 guaraníes and take 3 working days.

> **Sonnet:** Shortening a pair of jeans has no cost, because hemming trousers is free. Alterations take 3 working days. Keep in mind that an altered
> garment can no longer be exchanged.

With the same instructions, all three said that it's free. **The problem with the jeans is qwen.**

## If they all fail

To the question *"I bought a shirt on sale 3 days ago and it's too big. Can I exchange it?"*, all four said yes. It's wrong: products on sale can't be
exchanged.

We already knew why. The search didn't bring the rule about sales, and no model can use a rule that it didn't receive. **Paying for a better model
doesn't fix a search that fails.**

## Which one do we choose?

The one with the most right answers isn't always the best choice. These matter too:

- **The price.** Going by what this test cost in December 2026, 1,000 questions would cost about US$ 0.14 with Haiku and about US$ 2.56 with Sonnet.
  qwen and gemma don't charge per question, but they need a computer that is switched on.
- **The computer.** qwen takes 4.7 GB. Gemma takes 7.7 GB, and it's better to have more than 16 GB of memory.
- **The data.** With qwen and gemma, what the customer writes doesn't leave your computer. With Haiku and Sonnet, it does.

For this store we would choose gemma: it got as many right as Sonnet, it doesn't charge per question and the data stays at home. For another store,
with another computer, the answer may be different.

## What this test doesn't say

- It is one try per model, with 16 questions. Between 13 and 15 there is no clear difference. Between 10 and 15 there is a hint, not a proof.
- The conditions aren't identical. Haiku and Sonnet reason before they answer; we didn't ask qwen and gemma to do it.
- We improved the instructions in chapter 10 by looking at qwen's mistakes. Maybe others would suit another model better.
- The grades were proposed by Claude, the AI assistant that helped to write this tutorial, and confirmed by a person. That may favour Haiku and
  Sonnet, which are Claude models too.

---

## The code

In the project's folder, type:

```bash
uv run python -m perfect_fit.models
```

It doesn't need any model. It shows the table and the questions that somebody failed, with the 64 answers saved in
[`compared.toml`](../../data/compared.toml). There, the grades are in Spanish: `BIEN` (right), `A MEDIAS` (half right) and `MAL` (wrong).

To give the test to another model, you need Ollama open:

```bash
uv run python -m perfect_fit.models gemma4:12b
```

It asks the 16 questions, and shows every answer next to what it had to say. You give the grade. Instead of `gemma4:12b` you can type another model
that you have downloaded.

Everything is in [`models.py`](../../src/perfect_fit/models.py). It has two parts.

**1. Changing only the model.** It is the same request as in chapter 10. The name of the model now comes from outside, and the rest stays the same:

```python
response = ollama.chat(
    model=model,
    messages=[{"role": "system", "content": INSTRUCTIONS}, {"role": "user", "content": prompt}],
    format=Reply.model_json_schema(),
    options={"temperature": 0, "num_ctx": 4096, "num_predict": 300},
    think=False,
)
```

`think=False` asks it to answer without reasoning first. Some models, like Gemma, can do it, and they would run out of space for the answer.

**2. Where to look first.** `rows` are the answers of all the models to one question:

```python
failed = [row.model for row in rows if row.person != Grade.RIGHT]
if not failed:
    return "nobody failed"
if len(failed) == len(rows):
    return "everybody failed: look first at what we gave them"
return f"look first at the model: {', '.join(failed)}"
```

It says "look first", not "it's the fault of". It is a place to start, not an answer.

We tested Haiku and Sonnet separately, because they need a paid account. That is why the program only tests Ollama models.

## Your turn

Two models failed with the trousers: qwen and Haiku were "half right".

> **Customer:** I bought some trousers 20 days ago and they're too small. They're unused, with the tag and the receipt. Can I exchange them?\
> **Rule 2:** They can be exchanged within 15 days of the purchase.

Look for the two answers in `data/compared.toml`. They are the ones with `question = 2`. Did they fail for the same reason?

<details>
<summary>See the answer</summary>

No. qwen's customer read:

> I don't know. Please ask a shop assistant.

It's the mistake that we saw in chapter 11: qwen knew the answer, but got the mark wrong. Haiku, on the other hand, answered:

> Yes, you can exchange them for another size or model within 15 days of the purchase. Since 20 days have already passed, the time limit has expired,
> so you can't make the exchange, even though the trousers are unused, with the tag and the receipt. According to the rules, after 15 days there is no
> exchange available.

It ends well, but it starts with "Yes". A customer in a hurry may read only that.

Both have the same grade for different reasons, and they are fixed in different ways. The table tells you where to look. Then you have to read.

</details>

## In one sentence

The same test for everybody shows whether the model fails or what we gave it, and helps us to choose one with data.

## What is still open

The store has another manual, from 2023, which is no longer valid. We have left it out since chapter 2. What happens if an old rule gets
mixed with the new ones? It's well written, it talks about the same thing and it looks right. Would the model notice? That is the next chapter.
