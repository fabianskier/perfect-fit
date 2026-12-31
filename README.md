# perfect-fit

**English** · [Español](README.es.md)

A step-by-step tutorial, in simple words, to understand and build a RAG. The example is a
customer service assistant for Perfect Fit, a clothing and shoe store.

> The store and its manuals are fictional. They were written for this tutorial, so that no AI model could already know them.
> The programs read them in Spanish. You can read them in English too: [2025, in force](data/manual-2025.en.md), and
> [2023, the old one](data/manual-2023.en.md).

[![Watch the one-minute video: a chat where the AI makes up an answer, and the steps it skipped](docs/images/video-en.jpg)](docs/videos/perfect-fit-en.mp4)

**[Watch the video](docs/videos/perfect-fit-en.mp4)**: one minute, with voice and captions. The screen is a recreation. The answers are real,
translated from Spanish.

## Chapters

### Part 1: a RAG that works

1. [What is a RAG?](docs/en/01-what-is-a-rag.md)
2. [Preparing the information](docs/en/02-preparing-the-information.md)
3. [Test questions](docs/en/03-test-questions.md)
4. [Search by words](docs/en/04-search-by-words.md)
5. [Word stems](docs/en/05-word-stems.md)
6. [Embeddings](docs/en/06-embeddings.md)
7. [Answering](docs/en/07-answering.md)

### Part 2: measuring

8. [What is a good answer?](docs/en/08-what-is-a-good-answer.md)
9. [A model as the judge](docs/en/09-a-model-as-the-judge.md)
10. [Structured output](docs/en/10-structured-output.md)
11. [Traces](docs/en/11-traces.md)
12. [Comparing models](docs/en/12-comparing-models.md)

### Part 3: old rules and invented advice

13. [The old manual](docs/en/13-the-old-manual.md)
14. [Which rule says it?](docs/en/14-which-rule-says-it.md)

One of our four customers, the one with the shirt on sale, still gets a wrong answer. The chapters explain why.

## What you need

- **To read:** nothing. The first half of every chapter can be read without knowing how to program.
- **To run the code:** [uv](https://docs.astral.sh/uv/getting-started/installation/), and from chapter 6 on,
  [Ollama](https://ollama.com/download). Both are free, and every chapter says what to install.
- **For chapters 13 and 14:** the model `gemma4:12b` takes 7.7 GB, and it's better to have more than 16 GB of memory. With less, you can still
  read them.

Some chapters show results of Claude models, which are paid. You don't need them.

## How it was made

An AI assistant, Claude, helped to write the texts and the code, and a person reviewed them. The answers of the models are real, translated from
Spanish. Most come from a single try: they are examples, not measurements.

## License

The code is under the [MIT license](LICENSE).
