# 13. The old manual

**English** · [Español](../es/13-el-manual-viejo.md)

> **Problem:** a rule that is no longer valid looks a lot like a current one, and the model may answer with it.\
> **Concept:** filtering by metadata: the program takes out the old rules before searching.

You can read the first half without knowing how to program. The code comes later.

## The trousers, with two manuals

The store has two manuals: the one from 2025, which is valid today, and the one from 2023, which no longer is. Until now we left the old one out. This
time we mixed them, without telling the model which year each rule is from.

These are translated from Spanish, like all the quotes in this chapter:

> **Customer:** I bought some trousers 20 days ago and they're too small. They're unused, with the tag and the receipt. Can I exchange them?\
> **2025 rule, in force:** within **15 days** of the purchase.\
> **2023 rule, old:** within **30 days** of the purchase.\
> **gemma, with both manuals:** Yes, you can exchange the trousers for another size or model within 30 days of the purchase. You only have to bring the
> garment unused, with the tag on and the receipt.

It's wrong. The customer goes all the way to the store and is told no.

The model didn't make anything up: it copied a real rule that is no longer valid. It received both, and nothing told it which one was in force.

The search doesn't help either. It looks for texts that talk about the same thing as the question, and the old rule talks about the same thing.

## The idea: taking the old manual out of the drawer

At the counter there is a drawer with two manuals. You can stick a "do not use" sign on the old one. Or you can take it out of the drawer.

We take it out. In chapter 2, every card kept which manual it comes from and whether it's in force. Those facts about the card are the **metadata**.
Now the program uses them: before searching, it keeps only the cards in force.

> **gemma, only with the manual in force:** You can't exchange them because the time limit for exchanges is 15 days. Your purchase was 20 days ago.

Now it's right.

**A person says which manual is valid. The program obeys. The model decides nothing.**

## What if we only put up the sign?

We tried that too: every rule said whether it was in force, and we asked the model to use only those. We asked eight questions, with one try per
answer. With the manuals mixed and no sign, gemma used old rules in five answers. With the sign, in none. Without the old rules, in none either.

So **in this test the sign worked just as well**. Even so, we prefer to take them out, for two reasons:

- The sign is a request. The model obeyed this time, but nothing forces it to obey the next one. If the old rule isn't there, it can't be used.
- The model receives only three rules. Every old rule takes the place of a current one.

## What this test doesn't say

- They are our usual four customers, and four questions that we chose because the two manuals say different things. They show what can happen, not how
  often it happens.
- The answers were read by Claude, the AI assistant that helped to write this tutorial. A person approved how to count them, but didn't check them one
  by one.
- The filter doesn't fix everything. The shirt on sale is still wrong, because the search still doesn't bring the rule about sales. The lingerie and
  the shoes came out right with and without the old manual.
- If the person makes a mistake and marks the old manual as in force, the program obeys that too.

---

## The code

From this chapter on we use gemma, the one that we chose in chapter 12. You need Ollama running. In the project folder, type:

```bash
ollama pull embeddinggemma
ollama pull gemma4:12b
uv run python -m perfect_fit.old_manual
```

It answers the question about the trousers twice, and shows which rules the model received. The manuals and the answers are in Spanish:

```text
Both manuals
Rules: Cambio de talle o modelo (2023), Cambio de talle o modelo (2025), Devolución del dinero (2023)
Answer: Sí, podés cambiar el pantalón por otro talle o modelo dentro de los 30 días de la compra. [...]

Only the one in force
Rules: Cambio de talle o modelo (2025), Devolución del dinero (2025), Regalos (2025)
Answer: No puedes cambiarlo porque el plazo para cambios es de 15 días. Tu compra fue hace 20 días.
```

Everything is in [`old_manual.py`](../../src/perfect_fit/old_manual.py). It has two parts.

**1. What the person writes.** It was already in [`manuals.toml`](../../data/manuals.toml), since chapter 2:

```toml
[[manuals]]
year = 2023
file = "manual-2023.md"
in_force = false
```

**2. The filter.** It receives all the cards and returns only the ones in force:

```python
def only_in_force(cards: list[Card]) -> list[Card]:
    return [card for card in cards if card.in_force]
```

Then the same question is asked with all of them and with only those:

```python
write_report(question, cards, by_meaning)
write_report(question, only_in_force(cards), by_meaning)
```

The filter goes before the search. If it went after, the old rules could take all three places, and nothing would be left.

This filter was already in the earlier chapters, inside every program. Now you know what it's for.

If your computer has little memory, change `MODEL` to `qwen2.5:7b`. The answers will be different.

## Your turn

> **Customer:** I bought a jacket 10 days ago, it's unused, with the tag and the receipt. Do I get my money back?

Look for the rule "Refunds" in the translation of both manuals, [the one from 2023](../../data/manual-2023.en.md) and
[the one from 2025](../../data/manual-2025.en.md). What will the model answer with both? And only with the one in force? Then try it:

```bash
uv run python -m perfect_fit.old_manual "Compré una campera hace 10 días, está sin uso, con la etiqueta y la factura. ¿Me devuelven el dinero?"
```

<details>
<summary>See the answer</summary>

In 2023, money was refunded within 15 days. In 2025, only within 5. After that the customer gets a voucher, up to 15 days.

This is what gemma answered us:

> **With both manuals:** Yes, the money is refunded within 15 days of the purchase if the garment is unused, with the tag and the receipt.

> **Only with the one in force:** The money isn't refunded because the 5 days allowed have already passed. Since the purchase was 10 days ago, you get a
> voucher for the same value, up to 15 days.

The first one sounds as sure as the second. Reading only the answer, the customer can't know that it came from an old manual.

</details>

## In one sentence

A person marks which rules are valid, and the program takes out the rest before searching.

## What is still open

Now the model receives only rules in force. But in the same test, about the lingerie, qwen answered:

> You can't exchange underwear, so I suggest that you wear it and try it on at home. [...]

The first part is in the manual. The advice isn't in any rule. How do we find what the model adds on its own? That is the next chapter.
