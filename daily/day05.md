# Day 5: Structured output, flashcards and a quiz

**Why free text breaks code:** a model's normal answer is just text. Nice for me to read, but my code can't tell where the question ends and the options start. For a quiz, the code needs fixed fields: the question, four options and which one is right.

**How I fixed it:** I described the shape I want with Pydantic models in `studybuddy/schemas.py`:
- `Flashcard` (question, answer) and `FlashcardSet` (topic, list of cards)
- `QuizQuestion` (question, four options, `correct_index`, a one-line explanation) and `Quiz`

Then `llm.with_structured_output(Quiz)` makes the model hand back a filled-in `Quiz` object instead of text. Each field has a description, and the model reads those too, so they work like mini instructions.

**The shape can be right and the value still wrong.** The model always gives me a number for `correct_index`, but it could be 4 when only 0 to 3 exist. So `check_question()` checks every question in code: four options, index between 0 and 3, no repeated options. A broken question gets thrown away and StudyBuddy asks for a new one. I tested it with a question I broke on purpose, and it caught it: `correct_index is 4, but it must be between 0 and 3`.

One more trick: models often put the right answer in the same spot, so my code shuffles the four options and moves `correct_index` along with them.

**What I built today:**
- `make_flashcards(topic)` and `make_quiz(topic)` in `studybuddy/chains.py`
- `day05_challenge.py`: 5 flashcards, the broken-question test, and a 3-question quiz right in the terminal that keeps score

**My flashcards** (how LLMs are trained):
- What is the main goal of pre-training? Predict the next token from the text before it.
- What data is used for pre-training? Large, varied text collections from the web.
- What is fine-tuning? Training further on task-specific examples to do better at that task.
- How does RLHF work? The model writes answers, humans rank them, and a reward model guides the updates.
- What is a token? A piece of text (word, part of a word or character) that the model predicts.

**My quiz** (tokens and the context window): I scored 1 / 3 on my own quiz 😅 I got the token question right and mixed up the context window ones. Fair enough, that's exactly why I'm building a study buddy.

**Where the model got it wrong:** question 3 asked how to "preserve the most relevant information" when a prompt is longer than the context window, and its answer was "truncation of the oldest or least important tokens", called "the standard way". That's a bit off. Cutting text from the start is common, but it just throws information away, and plain truncation can't tell which tokens are important. Summarising the older part or pulling in only the relevant pieces (retrieval, which is RAG, coming up from Day 8) are common ways to actually keep what matters. So the format was perfect, but the content still needs a human check.

**What I learned:** structured output turns the model into something my code can rely on, because every answer comes back in the same shape. But "right shape" isn't "right answer", so I still check the values that matter in code, and I still read what it says with my own eyes.
