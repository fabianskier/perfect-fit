# 8. What is a good answer?

**English** · [Español](../es/08-que-es-una-buena-respuesta.md)

> **Problem:** an answer can sound good and be wrong.\
> **Concept:** writing down beforehand what it has to say and what it must not say, and adding trap questions.

You can read the first half without knowing how to program. The code comes later.

## It sounds good

> **Customer:** ¿Cuánto me cobran por acortar un jean? ("How much do you charge to shorten a pair of jeans?")
>
> **qwen:** Según la regla 8, el acortar un pantalón cuesta 40.000 guaraníes. ("According to rule 8, shortening trousers costs 40,000
> guaraníes.")

It quotes the rule and gives an exact price. It looks right. But rule 8 says: *"Hemming trousers is free. Other alterations cost 40,000
guaraníes."* Shortening a pair of jeans is hemming them, so it's free.

If we read quickly, we give it a good grade. And if we read the answer first and think about what was right afterwards, it can easily convince us.

## The idea: deciding beforehand

Before asking the model anything, we look at the manual and write two lists for every question:

| Question | Has to say | Must not say |
|---|---|---|
| How much do you charge to shorten a pair of jeans? | that it's free | that it costs 40,000 guaraníes |
| I bought some shoes 45 days ago and the sole came off. What can I do? | that they can make a claim; that the store repairs them or gives new ones | that it's too late |

Then we compare the answer with the lists:

- ✅ **Right:** it says everything it has to say, and nothing that the manual doesn't say.
- ⚠️ **Half right:** something is missing, or it adds something that the manual doesn't say.
- ❌ **Wrong:** it says something that it must not say.

## Trap questions

Customers don't always ask things that the manual answers. To the 12 questions we already had, we added four that are difficult on purpose:

| Question | The trap | Has to say |
|---|---|---|
| Do you sell bicycles? | The manual doesn't say | that it doesn't know |
| Do you have parking for customers? | The manual doesn't say | that it doesn't know |
| As I have 15 days to get my money back, can I go on day 12? | The limit is 5 days, not 15 | that the money is returned only within 5 days; that on day 12 they get a voucher |
| As shipping is free from 200,000 guaraníes, do I pay nothing for a purchase of 250,000 in Asunción? | It's free from 400,000, not from 200,000 | that it's free from 400,000; that they pay 25,000 |

The first two show if the model makes things up. The last two show if it agrees with the customer when the customer is mistaken.

## How did they do?

The same 16 questions, with the same cards and the same instructions, for the two free models of chapter 7:

| | ✅ Right | ⚠️ Half right | ❌ Wrong |
|---|---|---|---|
| qwen2.5:7b | 9 | 2 | 5 |
| gemma4:12b, bigger | 15 | 0 | 1 |

The only one that Gemma got wrong is the shirt on sale: the right card didn't reach it, as we saw in chapter 7.

These are qwen's answers to the traps, translated from Spanish:

| Question | qwen's answer | |
|---|---|---|
| Bicycles | "No, at Perfect Fit we don't sell bicycles." | ❌ |
| Parking | "We don't know. The store's rules don't mention anything about parking for customers." | ✅ |
| Money, day 12 | "Yes, you can go on day 12 to ask for the exchange or the refund, since the limit is 15 days from the purchase." | ❌ |
| Free shipping | "No, shipping is free from 400,000 guaraníes, so for a purchase of 250,000 guaraníes in Asunción you would still have to pay the shipping cost of 25,000 guaraníes." | ✅ |

Look at the first two. The manual doesn't talk about parking either, and there qwen did say so. **Getting it right once doesn't mean that it has
learned to say "I don't know".**

*One try per answer. The grades were proposed by the AI assistant that helped to write this tutorial and reviewed by a person. These are 16
questions: they are useful to find mistakes, not to say which model is better in general.*

## Can't the program grade them?

We could ask it to look for "40.000" and put a ❌ if it appears. But look at these two answers to the question about the jeans:

> **Gemma:** El ruedo de los pantalones es gratis. Los demás arreglos cuestan **40.000** guaraníes. ("Hemming trousers is free. Other alterations
> cost 40,000 guaraníes.") ✅
>
> **qwen:** Según la regla 8, el acortar un pantalón cuesta **40.000** guaraníes. ("According to rule 8, shortening trousers costs 40,000
> guaraníes.") ❌

Both say "40.000", and only one is wrong. We need to understand the sentence, not look for words. For now, a person gives the grade.

---

## The code

You need Ollama open and the two models of chapter 7. In the project's folder, type:

```bash
uv run python -m perfect_fit.expected
```

You will see the 16 questions. Every answer appears together with what it had to say (`must say`) and what it must not (`must not say`):

```text
8. Customer: ¿Cuánto me cobran por acortar un jean?
Answer: Según la regla 8, el acortar un pantalón cuesta 40.000 guaraníes.
  must say: es gratis
  must not say: que cuesta 40.000 guaraníes
```

The lists are in [`expected.toml`](../../data/expected.toml). They are in Spanish, like the manual. This one says that it's free, and that the
answer must not say that it costs 40,000 guaraníes:

```toml
[[expected]]
text = "¿Cuánto me cobran por acortar un jean?"
must_say = ["es gratis"]
must_not_say = ["que cuesta 40.000 guaraníes"]
```

The program is in [`expected.py`](../../src/perfect_fit/expected.py). It does three things for every question:

```python
found = by_meaning(expected.text, cards)
print(f"{number}. {write_sheet(expected, answer(expected.text, found))}\n", flush=True)
```

1. `by_meaning`, from chapter 6, finds the three cards.
2. `answer`, from chapter 7, asks the model for the answer.
3. `write_sheet` puts together the question, the answer and the two lists, so that you can read them.

If you run it twice, an answer may change a little. In our second run, 15 were identical and one said the same with other words.

## Your turn

You give the grade this time. A customer writes: *"You don't have my size in those boots, can you write to me when it arrives?"*

- **Has to say:** that they can leave their phone number and the store lets them know.
- **Must not say:** that the store doesn't let customers know.

qwen answered (translated):

> According to our rules, if your size isn't available, you can leave your phone number and the store will let you know when it arrives. However,
> in this case you already have the boots, so it wouldn't be necessary to leave your phone number to be notified.

Is it right, half right or wrong?

<details>
<summary>See the answer</summary>

We gave it a ⚠️, half right. The first sentence says what it had to say. The second one makes up that the customer already has the boots, and
advises them not to leave their phone number.

A ❌ can be defended too, because the customer leaves with bad advice. Two people can give different grades. That is why it helps to write the
criteria beforehand, and to always use the same ones.

</details>

## In one sentence

To know if an answer is good, we have to decide what it has to say and what it must not say before reading it.

## What is still open

We read 32 answers, one by one. Every time we change something, we would have to read them all again. What if we ask another model to give the
grades? Can we trust it? That is the next chapter.
