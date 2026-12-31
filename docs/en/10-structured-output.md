# 10. Structured output

**English** · [Español](../es/10-salida-estructurada.md)

> **Problem:** the model says "I don't know" in many ways, and a program can't notice.\
> **Concept:** also asking for a piece of data with a fixed shape, which the program can read.

You can read the first half without knowing how to program. The code comes later.

## Two ways to say the same thing

The manual doesn't talk about parking or uniforms. When we asked about them, qwen answered (translated from Spanish, like all the quotes in this
chapter):

> We don't know. The store's rules don't mention anything about parking for customers.

> They don't specify it in the store's rules, so we don't know.

A person understands that both mean "I don't know". But imagine that, in those cases, the store wants to pass the question to a shop assistant. How
can the program notice? Looking for the words "no lo sé" (I don't know) doesn't work: in Spanish, neither of the two has them.

## The idea: a mark

We ask the model for two things instead of one:

- the text for the customer;
- a mark, yes or no: do the rules answer the question?

| The customer asks | The manual | The mark |
|---|---|---|
| Can I pay by bank transfer? | Bank transfers are accepted | yes |
| Do you sell bicycles? | Says nothing | no |

Now the program doesn't have to understand the text. It only looks at the mark. This is called **structured output**: the answer always arrives with
the same shape, like a form.

And there is another advantage. To the question *"Can I bring my dog into the store?"*, qwen answered:

> I'm sorry, but animals are not allowed in the store.

It's made up, because the manual says nothing about animals. But it got the mark right: no. So the program drops that text, and the customer always
reads the same sentence: *"I don't know. Please ask a shop assistant."*

## "No" is not the same as "I don't know"

The model chooses the mark, and it can be wrong. To the question *"I bought a bikini and I didn't like how it fits, can I exchange it?"*, qwen
answered that it wasn't possible, and that is true. But its mark said that the rules didn't answer.

It mixed up two things:

- **The answer is "no".** The manual says that swimwear can't be exchanged. The mark has to be yes.
- **There is no answer.** The manual doesn't talk about it. The mark has to be no.

We can demand the shape. The meaning, we have to explain.

## One change at a time

We added the explanations one by one, and after every change we counted how many marks were right. We used 19 questions:

| What we changed | qwen2.5:7b | gemma4:12b |
|---|---|---|
| We only ask for the mark | 13 | 17 |
| We explain what it means | 16 | 19 |
| The mark goes before the text | 16 | 19 |
| We make clear that "it's not possible" is an answer too | 18 | 19 |

Look at the third row: that change didn't move any number. If we had made it together with the one before, it would look as if both had helped. **If
you change two things at once, you don't know which one worked.**

We wrote the last explanation after seeing qwen's mistakes. Does it only work for those questions? We tried it with 23 new ones: without that
explanation, qwen got 14 marks right; with it, 22. Gemma got all 23 right in both cases.

## Our four customers

With qwen and all the explanations:

| Customer | The mark | What the customer reads |
|---|---|---|
| The shirt on sale | yes | That it can be exchanged. **It's wrong** |
| The trousers, after 20 days | no | *"I don't know."* The manual does answer: it's too late |
| The lingerie | yes | That it can't be exchanged, with advice that the manual doesn't give. It's half right |
| The shoes | yes | That they can be claimed. It's right |

The one for the trousers is the only mark that qwen still got wrong in the 19 questions. It's annoying, but the customer ends up talking to a shop
assistant.

The shirt is worse. The search didn't find the rule about sales, and the model answered with another one. **The mark says whether the model believes
that the rules answer. It doesn't say whether the answer is right.** For that we still need chapters 8 and 9.

*One try per question and version. A program counted the marks; of the texts, only the four customers' have a grade, proposed by Claude and reviewed
by a person. We left out 2 of the new questions, because the search didn't bring a rule that was needed.*

---

## The code

You need Ollama open and the two models of chapter 7. In the project's folder, type:

```bash
uv run python -m perfect_fit.structured
```

It answers three examples: the bank transfer, the bicycles and the bikini. You can also ask your own question, in Spanish. This one is "do you have
wifi?":

```bash
uv run python -m perfect_fit.structured "¿Tienen wifi?"
```

Everything is in [`structured.py`](../../src/perfect_fit/structured.py). It has three parts.

**1. The shape.** There are two fields: the mark, which is true or false, and the text.

```python
class Reply(BaseModel):
    rules_answer_it: bool
    answer: str
```

`BaseModel` comes from Pydantic, a library that checks that the data has the shape we expect.

**2. The request.** The instructions are the ones of chapter 7, but instead of "say that you don't know" they explain the mark:

> En `rules_answer_it` poné true si las reglas contestan la pregunta, y false si no la contestan. Si las reglas dicen que algo no se puede, también
> contestan: poné true.

In English: "In `rules_answer_it`, put true if the rules answer the question, and false if they don't. If the rules say that something isn't possible,
they answer too: put true."

And we give the shape to Ollama, in `format`:

```python
response = ollama.chat(
    model=MODEL,
    messages=[{"role": "system", "content": INSTRUCTIONS}, {"role": "user", "content": prompt}],
    format=Reply.model_json_schema(),
    options={"temperature": 0, "num_ctx": 4096, "num_predict": 300},
)
```

`num_predict` is a limit on the length. We added it because, in our trials, some replies never ended. One of Gemma's filled up with blank spaces.

**3. The decision.** A reply can arrive cut by that limit. That is why there are three cases, not two:

```python
try:
    reply = Reply.model_validate_json(raw)
except ValidationError:
    return Result(Outcome.BROKEN, DONT_KNOW)
if not reply.rules_answer_it:
    return Result(Outcome.NOT_IN_RULES, DONT_KNOW)
```

If the reply can't be read, or if the mark is `false`, the customer reads the fixed sentence. Only in the third case do they read the model's text.

The program doesn't pass the question to anybody yet. But now it knows when to do it.

## Your turn

A customer asks two questions together: *"Can I pay by bank transfer? And do you have parking?"*

The manual answers the first one, but not the second. Which mark should the model choose? Think about it, and then try it. In Spanish it is
`"¿Puedo pagar con transferencia? ¿Y tienen estacionamiento?"`.

<details>
<summary>See the answer</summary>

Neither of them is right. With "yes", the program doesn't find out that an answer is missing. With "no", it drops one that was right.

We tried it once. qwen chose yes, and answered:

> Yes, you can pay by bank transfer. Nothing is mentioned about parking, so no parking service is offered.

The second part is made up: the manual not mentioning it doesn't mean that there isn't any.

The problem is our form, which has a single mark for the whole question. One solution would be to separate the questions and put a mark on each one.
We haven't tried it.

</details>

## In one sentence

Structured output gives the program a piece of data that it can read without guessing, but the model still chooses that data.

## What is still open

The shirt is still wrong, and we know why: we checked by hand which rules the search brought. What if there are a hundred wrong answers? We need the
program to write down every step, so that we can see which one failed. That is the next chapter.
