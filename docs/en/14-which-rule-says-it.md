# 14. Which rule says it?

**English** · [Español](../es/14-que-regla-lo-dice.md)

> **Problem:** the answer adds things that no rule says.\
> **Concept:** groundedness: every part of the answer has to come from a rule.

You can read the first half without knowing how to program. The code comes later.

## The advice about the lingerie

These are translated from Spanish, like all the quotes in this chapter:

> **Customer:** I bought a lingerie set 4 days ago and I didn't like how it fits. It has the tag and I have the receipt. Can I exchange it?\
> **Rule 5:** Underwear, socks and swimwear can't be exchanged or returned, unless they have a factory fault.\
> **qwen:** You can't exchange underwear, so I suggest that you wear it and try it on at home. If you don't like the fit, you could try to adjust it or
> look for another model in the store.

The "no" is right. The search brought the correct rule, and the rule is in force. But the rest is advice that the model added on its own, and the
customer reads it as if the store had said it.

## The idea: asking where each part comes from

We split the answer into parts, and for each one we ask: **which rule says this?**

| Part | Rule |
|---|---|
| You can't exchange underwear | 5 |
| I suggest that you wear it and try it on at home | None |
| You could try to adjust it or look for another model in the store | None |

If a rule says it, the part is **backed**, or grounded. If not, the model added it.

To avoid doing it by hand, we ask another model. One answers and the other one checks.

## The checker is like a guard

A guard can fail in two ways: letting a thief go, or stopping an honest customer. So can our checker: it lets an invention go, or it flags something
that is fine.

At first, gemma stopped too many honest customers. For example, the rule says that clothes are dried without a dryer, and one answer said:

> That's why you shouldn't put the T-shirt in the dryer.

Gemma flagged it, because no rule says it with those words. But it follows from the rule. So we added one sentence to its instructions: a conclusion
that comes from a rule and from what the customer said is backed too.

We tried it with the answers of chapter 12, except the ones that only say "I don't know". That left 55, and 5 of them had something that wasn't backed:

| gemma | Found, of 5 | Flagged by mistake |
|---|---|---|
| Without the sentence | 3 | 14 |
| With the sentence | 2 | 3 |

It flags far fewer by mistake, but it misses one more invention. We kept the sentence: if a checker warns all the time, nobody listens to it.

## What about a paid model?

We gave the same 55 answers to two Claude models, with the instructions without the new sentence:

| Checker | Found, of 5 | Flagged by mistake | Cost of the 55 |
|---|---|---|---|
| gemma4:12b, with the sentence | 2 | 3 | free |
| Claude Haiku 5.5 | 3 | 2 | US$ 0.013 |
| Claude Sonnet 5.6 | 5 | 2 | US$ 0.20 |

Sonnet found all five. We stay with gemma, because it's free and anyone can try it. It still finds the two pieces of invented advice: the one about the
lingerie, and another one that sent the customer to a tailor.

## Backed doesn't mean correct

The shirt on sale is still wrong: the model says that it can be exchanged. But when gemma checks it, that part **passes**. Rule 2 says that clothes can
be exchanged within 15 days, and that's where it came from. The problem is a different one: the search didn't bring the rule about sales.

This check answers "does it come from the rules that it received?". The lists of chapter 8 answer "is it correct?". We need both.

## What this test doesn't say

- It's a single try per answer, and five inventions aren't enough to say how often each checker fails.
- The five were written down by Claude, the AI assistant that helped to write this tutorial, before the test. A person confirmed them after seeing the
  results. Haiku and Sonnet are Claude too, so that list may favour them.
- We wrote the sentence after seeing gemma's mistakes in those same answers. That's why we tried it with 35 others: it flagged 3 by mistake instead of
  5, and it still flagged the 3 that had an error.
- That "3 of 3" sounds better than it is. The store had sent the wrong product, and the answer said that the customer pays the shipping of the exchange.
  That's false, and gemma accepted it. It flagged the other half of the sentence, which was true.

That's why the program doesn't delete or correct anything. **It says which answers are worth a look, and a person decides.**

---

## The code

You need Ollama running and the two models of chapter 13. In the project folder, type:

```bash
uv run python -m perfect_fit.support
```

It checks the answer about the lingerie, in Spanish. The parts are the ones in the table above:

```text
- No puedes cambiar la ropa interior
  5. Ropa interior y trajes de baño
- por lo que te sugiero que lo uses y lo pruebes en casa.
  NO RULE SAYS IT
- Si no te gusta el ajuste, podrías intentar ajustarlo o buscar otro modelo en la tienda.
  NO RULE SAYS IT
```

Everything is in [`support.py`](../../src/perfect_fit/support.py). It has two parts.

**1. What the model fills in.** For each part, the copied text and the number of the rule. If there is none, 0:

```python
class Part(BaseModel):
    text: str
    rule: int
```

It's the structured output of chapter 10.

**2. What the program checks.** The checker makes mistakes too, so we don't just believe it:

```python
if not is_copied(part.text, answer):
    return Checked(part.text, Support.UNCLEAR)
for card in found:
    if card.number == part.rule:
        return Checked(part.text, Support.BACKED, card)
return Checked(part.text, Support.NOT_BACKED)
```

1. If the part isn't in the answer, the model wrote something else. The result is `UNCLEAR`: a person has to look.
2. If the rule is one of those that the assistant received, the part is backed.
3. If not, it isn't. A rule that the assistant didn't receive doesn't count either.

The first check is needed. When we tried qwen as the checker, it sometimes copied the rule instead of the answer, and it didn't see the advice about the
lingerie. If your computer can't run gemma, you can still follow this chapter by reading it.

## Your turn

> **Customer:** Does the gift card expire?\
> **Rule 25:** The gift card expires after 12 months. It can be used in several purchases, but it can't be exchanged for money.\
> **Answer:** Yes, the gift card expires 12 months after it is issued. It can be used in several purchases, but it can't be exchanged for money.

Be the checker yourself: is there anything that the rule doesn't say? Then see whether gemma notices it:

```bash
uv run python -m perfect_fit.support "¿La tarjeta de regalo vence?" "Sí, la tarjeta de regalo vence a los 12 meses desde su emisión. Se puede usar en varias compras, pero no se cambia por dinero."
```

<details>
<summary>See the answer</summary>

"After it is issued" ("desde su emisión"). The rule says 12 months, but not when they start. It could be from the purchase or from the first use.

When we tried it, gemma didn't notice, and gave rule 25 to everything:

```text
- Sí, la tarjeta de regalo vence a los 12 meses desde su emisión.
  25. Tarjeta de regalo
- Se puede usar en varias compras, pero no se cambia por dinero.
  25. Tarjeta de regalo
```

Of the three models in the table, only Sonnet found it. A whole piece of advice is easy to see. Three words inside a correct sentence aren't.

</details>

## In one sentence

For each part of the answer we ask which rule says it, and a person looks at what has no rule.

## What is still open

The tutorial ends here, but not everything is solved:

- **The shirt on sale still gets a wrong answer.** The search doesn't bring rule 4, and checking the answer doesn't fix that.
- **Our store is small.** It has 30 rules in force, and none of them is about one product in particular. We didn't test if the search still works with
  hundreds of products.

If you want to go on by yourself, these are two good places to start.
