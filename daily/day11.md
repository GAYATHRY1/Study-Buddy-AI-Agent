# Day 11: A RAG chatbot with sources (StudyBuddy v0.2)

**The big idea:** until today the model answered from memory, like a closed-book exam. RAG makes it an open-book exam: StudyBuddy first finds the right chunks in my notes (the Day 10 retriever), pastes them into the prompt, and the model answers only from them. Every chunk carries a label like `[transformer.pdf p.10]`, so each answer can say where it came from and I can open the page and check.

**What I learned:**
- **RAG in three steps:** Retrieve the chunks, Augment the prompt with them, Generate the answer.
- **Grounding:** the prompt says "answer only from the context below". That one line is what stops the model from filling gaps with things it half remembers.
- **Sources:** each chunk goes into the prompt with its file and page, and the model is asked to end with the sources it used.
- **"I don't know":** if the notes don't cover the question, the model has to say "I don't know from these notes." instead of guessing.

## Closed book vs open book

Same question, "How much text can my Groq model read at once?"

- **Plain model, no notes:** a long, confident answer with tables saying Groq models read **8k tokens**. Wrong for my model.
- **rag_chain with my notes:** **about 131,000 tokens**, with `my-genai-notes.txt` as the source.

That's hallucination in action, and also why RAG exists.

## Five questions my notes answer

| # | Question | Source it named | Right? |
|---|---|---|---|
| 1 | Why does an LLM sometimes make up facts that are not true? | large-language-model.pdf p.14 | Yes, the hallucination part |
| 2 | What are deepfakes and why are people worried about them? | generative-ai.pdf p.12 and p.14 | Yes |
| 3 | What is retrieval-augmented generation (RAG) and why is it used? | large-language-model.pdf p.8 | Yes. I expected the Generative AI PDF, but the LLM PDF explains it better |
| 4 | How much text can my Groq model read at once? | my-genai-notes.txt | Yes, 131,000 tokens, about a 250-page book |
| 5 | What does the attention mechanism do in a transformer? | transformer.pdf p.10 | Yes |

## Two questions my notes don't answer

| # | Question | Answer |
|---|---|---|
| 6 | Who won the ICC Cricket World Cup in 2023? | "I don't know from these notes." |
| 7 | How much does Groq charge per month for its paid plan? | "I don't know from these notes." |

Q7 was the tricky one: my notes do talk about Groq, so the retriever pulled my notes file in, but they say nothing about prices. It still said "I don't know" instead of making up a number.

**Score: 5 of 5 answered with a real source and page, 2 of 2 honest "I don't know".** No need to change the prompt or the chunk size this time. Each answer took about a second or less on Groq.

## Small things I noticed
- The model doesn't always write sources the same way: sometimes `**Source:**`, sometimes a list, once in 【 】 brackets. The check still found them because the file and page are always written exactly like the labels.
- My checker counted `transformer.pdf p.1` as found inside `transformer.pdf p.10`. Fixed it so a page number has to end there.
- The Day 10 reference-list problem is still there: for Q2, two of the four chunks were from the reference pages (generative-ai.pdf p.34 and p.39). It didn't hurt today, because the model just skipped them and answered from the real chunks. Dropping those pages before indexing is still on my list.

## What I built today
- `studybuddy/rag.py`: `rag_chain` from the challenge page (prompt + retriever + model), plus `ask()` that also returns the chunks it read, a closed-book chain for comparison, and two small checks: `said_dont_know()` and `cited_sources()`
- `app.py`: a new **Ask my notes** mode. The answer shows with a "Sources" box you can open to see each chunk, its file and page, and a tick on the ones the answer named
- `day11_challenge.py`: closed book vs open book, the 7 questions, and a score at the end

This is StudyBuddy v0.2.
