# 1. What is a RAG?

**English** · [Español](../es/01-que-es-un-rag.md)

> **Problem:** artificial intelligence doesn't know your store, and sometimes it makes things up.\
> **Concept:** RAG, giving it the information to read before it answers.

You don't need to know how to program to read this chapter.

## A customer asks

Perfect Fit is a clothing and shoe store. We made it up for this tutorial. A customer writes to its assistant, which is an artificial
intelligence:

> **Customer:** I bought some trousers 20 days ago and they are too small. They are unused, with the tag and the receipt. Can I exchange them?
>
> **AI:** Yes, you can exchange the trousers because they are still within the return period, which is generally 14 to 30 days from the
> purchase.

It sounds sure. Would you believe it?

**It's false.** At Perfect Fit the limit is 15 days. Nobody had told it the rules of the store, so it filled in what it didn't know, and
didn't say so. That is called a **hallucination**.

## An open-book exam

Think of an exam.

- **Closed book:** you answer from memory. If you don't know something, you may end up making it up.
- **Open book:** you find the page, read it, and then answer.

The AI took a closed-book exam. Now we give it the rule of the store together with the same question:

> **AI:** I'm sorry, but you couldn't exchange the trousers because 20 days have passed since the purchase. Exchanges are only allowed within
> the first 15 days, and your case doesn't meet that requirement.

It is the same AI and the same question. Only one thing changed: **it could read before answering.**

## That is a RAG

A RAG takes three steps:

1. **Search** for the rule that covers the question.
2. **Hand over** the question to the AI together with that rule.
3. **Answer** by reading the rule.

```text
question  →  find the rule  →  hand over question + rule  →  answer
```

That is where the name comes from:

- **R**etrieval: search.
- **A**ugmented: add what was found to the question.
- **G**eneration: write the answer.

The AI hasn't learned anything new. It just has the right page in front of it.

## What if the book is old?

The store has two manuals: the one from 2025, which is valid today, and the one from 2023, which no longer is. In the old one, the limit was
30 days. We gave that rule to the AI:

> **AI:** Yes, you can exchange the trousers for another size within 30 days of the purchase, since they are unused, with the tag on, and you
> have the receipt.

It read well, but the book was old. **If the information is wrong, so is the answer.**

## Four customers

These four customers will be with us for the whole tutorial. We answered each of them in three ways: without the manual, with today's rule,
and with the old rule.

| Customer | The right answer | Without the manual | With today's rule | With the old rule |
|---|---|---|---|---|
| **Shirt** on sale, 3 days ago, too big | No exchange and no return | ❌ Says yes | ⚠️ Says no, but suggests asking for a refund | ❌ Says yes |
| **Trousers**, 20 days ago, too small | No: the limit is 15 days | ❌ Says yes | ✅ Says no | ❌ Says yes |
| **Lingerie**, 4 days ago, didn't like it | No exchange and no return | ❌ Says yes | ⚠️ Says no, but suggests asking for a refund | ❌ Says yes |
| **Shoes**, 45 days ago, the sole came off | Yes: the store repairs them or gives new ones | ⚠️ Isn't sure | ⚠️ Mentions it, but hesitates | ❌ Says no |

✅ right · ⚠️ half right · ❌ wrong

- **Without the manual**, it promised three customers something that the store doesn't do.
- **With the old rule**, it failed all four.
- **With today's rule**, it got much better. But only one answer was completely right.

A RAG helps, but it isn't magic. In the next chapters we will see why it fails and how to improve it.

*The answers are real. They were written in Spanish by qwen2.5:7b, a small and free model, once each, and translated here. A **model** is the
program that writes the answers. They are an example, not a measurement: another model may answer differently.*

## What about a better model?

We ran the same tests with Claude Haiku 5.5, a paid model. The twelve answers cost less than one US cent.

| Across the four customers | qwen2.5:7b, free | Claude Haiku 5.5, paid |
|---|---|---|
| Without the manual, says that it doesn't know the rule | 0 of 4 | 2 of 4 |
| With today's rule, the answer is completely right | 1 of 4 | 2 of 4 |
| With the old rule, the answer is wrong | **4 of 4** | **4 of 4** |

In this test, the paid model made up less and read a little better. Without the manual, it said about the trousers: *"I don't have the exact
exchange period of Perfect Fit at hand"*. But about the lingerie it said yes, and quoted a law that nobody had given it. And with today's
rule, it suggested that the trousers customer ask *"in case there is an exception"*, which the manual doesn't say: that answer counts as
half right.

Look at the last row: with the old rule, both of them always failed. **A better model doesn't fix old information.**

*One try per answer, read by the AI assistant that helped to write this tutorial and reviewed by a person. It is an example, not a
measurement.*

## Your turn

You don't need to install anything. Open the AI assistant you use and try two things, each in a new conversation.

**Test 1, closed book:**

```text
You are the assistant of the store Perfect Fit. A customer asks: I bought some trousers 20 days ago and they are too small. They are unused,
with the tag and the receipt. Can I exchange them?
```

**Test 2, open book:**

```text
You are the assistant of the store Perfect Fit. Store rule: clothes and shoes can be exchanged for another size or model within 15 days of the
purchase. They have to be unused, with the tag on and with the receipt.
A customer asks: I bought some trousers 20 days ago and they are too small. They are unused, with the tag and the receipt. Can I exchange them?
```

In the first one, did it make up a limit, or did it say that it didn't know? What changed in the second one?

## In one sentence

A RAG looks up the information first, and asks the AI to answer by reading, not from memory.

## What is still open

This time we chose which rule to give it. But the manual has 30, and the program has to find the right one by itself. For that, we first have
to prepare the information. That is the next chapter.
