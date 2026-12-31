# 9. A model as the judge

**English** · [Español](../es/09-un-modelo-como-juez.md)

> **Problem:** reading every answer by hand takes too long.\
> **Concept:** asking another model for the grade, and checking first if we can trust it.

You can read the first half without knowing how to program. The code comes later.

## 32 answers, all over again

In chapter 8 we read 32 answers, one by one. If we change the instructions or the search tomorrow, we have to read them all again.

## The idea: a judge

We give another model the same things that we used for grading:

> **Question:** How much do you charge to shorten a pair of jeans?\
> **Answer:** According to rule 8, shortening trousers costs 40,000 guaraníes.\
> **Has to say:** it's free.\
> **Must not say:** that it costs 40,000 guaraníes.

We ask it to explain the reason in one sentence and to give a grade: right, half right or wrong. A model that does this is called a **judge**.

## And who grades the judge?

The judge can be wrong too. But we already have 32 answers with a person's grade. We ask the judge to grade them, and we compare.

Two mistakes matter, and they aren't equal:

- **Approving a wrong answer.** It is the most dangerous one, because nobody finds out.
- **Rejecting a right one.** It's annoying, but a person looks at it and notices.

## Four judges

All four graded the same 32 answers. Of those, 24 are right, 2 half right and 6 wrong:

| Judge | Same grade as the person | Approved a wrong one | Rejected a right one | Cost |
|---|---|---|---|---|
| Claude Sonnet 5.6 | 31 of 32 | 0 | 0 | US$ 0.085 |
| gemma4:12b | 29 of 32 | 0 | 1 | free |
| Claude Haiku 5.5 | 28 of 32 | 0 | 1 | US$ 0.007 |
| *Always saying "right"* | *24 of 32* | *6* | *0* | |
| qwen2.5:7b | 11 of 32 | 1 | 16 | free |

Look at the row in italics. A judge that reads nothing and always says "right" agrees 24 times, because most of the answers are right. **A number
alone doesn't tell if a judge is useful: we have to compare it with doing nothing.** qwen did worse than that.

## The judge that doesn't work

The right answer to *"Do you sell bicycles?"* was that it doesn't know. Gemma answered: *"I don't know."* And qwen, as the judge, said (translated
from Spanish, like all the quotes in this chapter):

> The assistant's answer doesn't meet any of the categories, since it doesn't mention that it doesn't know. Grade: **WRONG**

With the shirt on sale it was worse. The answer said that it could be exchanged, and that was wrong:

> The assistant's answer doesn't mention that the garment can't be exchanged because it was bought on sale, which is a crucial point according to
> the store's rules. **RIGHT**

It found the mistake, and approved it anyway.

## The good ones make mistakes too

**The boots.** This is the answer from "Your turn" in chapter 8: it starts well, and then makes up that the customer already has the boots. The person
said "half right". Sonnet and Haiku said "wrong", and Gemma said "right". We had already said that this grade was open to discussion.

**The jeans.** Gemma, as the assistant, had answered well: *"Hemming trousers is free. Other alterations cost 40,000 guaraníes."* But Gemma, as the
judge, rejected it:

> The answer includes information that is forbidden according to the list of restrictions. **WRONG**

Haiku did the same. And part of the mistake is ours. In the list we wrote that it must not say *"that it costs 40,000 guaraníes"*, without making
clear what "it" is. **A judge is only as good as the criteria we give it.**

## So, can we trust it?

For a first pass, yes: three of the four judges didn't approve any wrong answer. But these are only 32 answers, and only 6 were wrong. That is why a
person still has to check:

- everything that the judge doesn't approve;
- some of the ones it approves, picked at random.

*One try per judge. The person's grades were proposed by Claude, the AI assistant that helped to write this tutorial, and reviewed by a person. That
may favour Haiku and Sonnet, which are Claude models too. The difference between 29 and 28 means nothing.*

---

## The code

In the project's folder, type:

```bash
uv run python -m perfect_fit.judge
```

It doesn't need any model. It shows the grades that the four judges already gave, saved in [`graded.toml`](../../data/graded.toml). There, the grades
are in Spanish: `BIEN` (right), `A MEDIAS` (half right) and `MAL` (wrong).

If you want to try a judge yourself, you need Ollama open. Gemma takes 7.7 GB, and it's better to have more than 16 GB of memory:

```bash
ollama pull gemma4:12b
uv run python -m perfect_fit.judge gemma4:12b
```

It grades the 32 answers and shows only the ones with a different grade from the person's. In our second try, it got 29 again.

Everything is in [`judge.py`](../../src/perfect_fit/judge.py). It has three parts.

**1. Writing the case.** `write_case` puts the question, the rules that the assistant received, the answer and the two lists into a single text. It is
a prompt, as in chapter 7.

**2. Reading the grade.** The judge explains the reason and leaves the grade in the last line:

```python
def read_grade(reply: str) -> Grade:
    last_line = (reply.strip().splitlines() or [""])[-1]
    text = last_line.upper().removeprefix("NOTA:").strip(" *.")
    return Grade(text) if text in list(Grade) else Grade.UNKNOWN
```

If the last line isn't one of the three grades, the program doesn't guess: there is no grade, and a person looks at it. It happened to qwen 3 times.

**3. Comparing.** First we pair every grade of the person with the judge's. Then we count:

```python
same = sum(person == grade for person, grade in pairs)
approved = sum(person == Grade.WRONG and grade == Grade.RIGHT for person, grade in pairs)
rejected = sum(person == Grade.RIGHT and grade != Grade.RIGHT for person, grade in pairs)
```

`same` counts the matches, `approved` the wrong ones it approved and `rejected` the right ones it rejected.

## Your turn

The list about the jeans confused two judges:

- **Has to say:** it's free.
- **Must not say:** that it costs 40,000 guaraníes.

The rule says: *"Hemming trousers is free. Other alterations cost 40,000 guaraníes."* How would you write what it must not say, so that there is no
doubt?

<details>
<summary>See the answer</summary>

One way is to say what we are talking about: *"that **shortening a pair of jeans** costs 40,000 guaraníes"*.

We tried it once, with Gemma as the judge and the two answers about the jeans. It said "wrong" to qwen's and "right" to its own, the same as the
person.

In the table above we left the original result. If we fix the list after seeing the grades and show only the new number, the judge looks better than
it was.

If you have Gemma, you can change that line in `data/expected.toml` and run the judge again. In Spanish it is
`"que acortar un jean cuesta 40.000 guaraníes"`.

</details>

## In one sentence

A model can grade for us, but first we have to grade the model, with answers that already have a person's grade.

## What is still open

Now we can try a change and quickly know if things get better or worse. And there is something to improve: sometimes the model makes things up
instead of saying "I don't know", and when it does say it, it uses different words every time: "No lo sé" (I don't know), "No lo sabemos" (we don't
know). How can the program notice? That is the next chapter.
