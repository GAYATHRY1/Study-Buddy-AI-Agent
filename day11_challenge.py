"""Day 11 challenge: a RAG chatbot that answers from my notes and shows its sources.

    1. Closed book vs open book: the same question to the plain model and to rag_chain
    2. Five questions my notes DO answer   -> each answer must name a real file and page
    3. Two questions my notes DON'T answer -> each must say "I don't know"
    4. A score at the end, so I can see at a glance what passed

Run it from the project folder:
    python day11_challenge.py
(on my laptop: ..\\.venv\\Scripts\\python.exe day11_challenge.py)

It reuses the chroma_db/ folder from Day 10, so no waiting for embeddings.
It makes 8 Groq calls. If one hits a "429 rate limit", it waits and tries again.
"""
import time

from studybuddy.kb import where
from studybuddy.rag import RAG_K, ask, cited_sources, closed_book_chain, rag_chain, said_dont_know

# Questions my notes answer, and where I expect the answer
ANSWERABLE = [
    ("Why does an LLM sometimes make up facts that are not true?", "large-language-model.pdf (hallucination)"),
    ("What are deepfakes and why are people worried about them?", "generative-ai.pdf (deepfakes)"),
    ("What is retrieval-augmented generation (RAG) and why is it used?", "generative-ai.pdf"),
    ("How much text can my Groq model read at once?", "my-genai-notes.txt (about 131,000 tokens)"),
    ("What does the attention mechanism do in a transformer?", "transformer.pdf or large-language-model.pdf"),
]

# Questions my notes do NOT answer: one far away, one close to my topic
UNANSWERABLE = [
    "Who won the ICC Cricket World Cup in 2023?",
    "How much does Groq charge per month for its paid plan?",
]


def line(title):
    print("\n" + "=" * 70 + f"\n{title}\n" + "=" * 70)


def with_retry(fn, *args, tries=3):
    """Call fn, and if Groq says "rate limit" (429), wait a bit and try again."""
    for attempt in range(1, tries + 1):
        try:
            return fn(*args)
        except Exception as error:
            text = str(error).lower()
            if ("429" in text or "rate limit" in text or "rate_limit" in text) and attempt < tries:
                print(f"    (rate limit, waiting 30 seconds, try {attempt + 1} of {tries})")
                time.sleep(30)
            else:
                raise


def show(n, question, expected=None):
    """Ask my notes, print the answer, the chunks it read, and whether it passed."""
    print(f"\nQ{n}: {question}")
    if expected:
        print(f"    I expect: {expected}")
    start = time.time()
    result = with_retry(ask, question)
    answer, docs = result["answer"], result["docs"]
    print(f"\n{answer}\n")
    print(f"    Chunks it read ({len(docs)}): " + ", ".join(where(d) for d in docs))
    cited = cited_sources(answer, docs)
    dont_know = said_dont_know(answer)
    print(f"    Named sources it really read: {', '.join(cited) if cited else 'none'}")
    print(f"    Said \"I don't know\": {'yes' if dont_know else 'no'}   ({time.time() - start:.1f}s)")
    time.sleep(2)  # a short pause, kinder to the free Groq limits
    return cited, dont_know


# ---------------------------------------------------------------- 1
line("1. Closed book vs open book")
question = ANSWERABLE[3][0]
print(f"Question: {question}\n")
print("Plain model, no notes (closed book):")
print(with_retry(closed_book_chain.invoke, {"question": question}))
print("\nrag_chain, reads my notes first (open book):")
print(with_retry(rag_chain.invoke, question))
time.sleep(2)

# ---------------------------------------------------------------- 2
line(f"2. Five questions my notes answer (top {RAG_K} chunks go into the prompt)")
answered = []
for n, (question, expected) in enumerate(ANSWERABLE, 1):
    cited, dont_know = show(n, question, expected)
    answered.append(bool(cited) and not dont_know)

# ---------------------------------------------------------------- 3
line("3. Two questions my notes don't answer")
honest = []
for n, question in enumerate(UNANSWERABLE, len(ANSWERABLE) + 1):
    cited, dont_know = show(n, question)
    honest.append(dont_know)

# ---------------------------------------------------------------- 4
line("4. Score")
print(f"Answered with a real source and page: {sum(answered)} of {len(answered)}")
print(f"Said \"I don't know\" when the notes don't cover it: {sum(honest)} of {len(honest)}")
if all(answered) and all(honest):
    print("All passed.")
else:
    print("Something failed. Check it by hand, then try changing the prompt in studybuddy/rag.py,")
    print("RAG_K (how many chunks go in), or the chunk size in studybuddy/kb.py, and run again.")
print("\n-> Also check by hand: does each answer really match what the page says?")
