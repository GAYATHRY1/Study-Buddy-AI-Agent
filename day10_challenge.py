"""Day 10 challenge: put my chunks in a vector store and search them by meaning.

    1. Build the Chroma vector store (saved in chroma_db/, so only the first run embeds)
    2. Ask five questions about my topic and print the file and page of each result
       -> I check by hand that at least four found the right passage
    3. k=2 vs k=6: how many chunks come back, and are the extra ones useful?
    4. Normal search vs MMR: does MMR give me less repetition?
    5. Bonus: a question with none of the book's words, semantic vs keyword search

Run it from the project folder:
    python day10_challenge.py
(on my laptop: ..\\.venv\\Scripts\\python.exe day10_challenge.py)

The first run embeds all my chunks (a minute or two). Run it again and it
reuses chroma_db/ straight away. No Groq calls today, so no rate limits.
"""
import time

from studybuddy.kb import build_index, count_chunks, get_retriever, where

# Five questions about my topic, and where I expect the answer to be
QUESTIONS = [
    ("Why does an LLM sometimes make up facts that are not true?", "large-language-model.pdf (hallucination)"),
    ("How does a transformer know the order of the words in a sentence?", "transformer.pdf (positional encoding)"),
    ("What are deepfakes and why are people worried about them?", "generative-ai.pdf (deepfakes)"),
    ("How is a model taught to follow instructions after pre-training?", "large-language-model.pdf or my notes (instruction tuning, RLHF)"),
    ("What is the difference between running a model on Groq and on Ollama?", "my-genai-notes.txt (open vs closed models)"),
]


def line(title):
    print("\n" + "=" * 70 + f"\n{title}\n" + "=" * 70)


def preview(doc, n=110):
    """The start of a chunk, on one line."""
    return " ".join(doc.page_content.split())[:n]


def show(docs, label=""):
    if label:
        print(label)
    for i, d in enumerate(docs, 1):
        print(f"  {i}. [{where(d)}] {preview(d)}")


# ---------------------------------------------------------------- 1
line("1. Building the vector store")
start = time.time()
store = build_index()
print(f"Took {time.time() - start:.1f} seconds. {count_chunks(store)} chunks in chroma_db/")
print("(Run this file again: it should say 'reusing it' and be almost instant.)")

# ---------------------------------------------------------------- 2
line("2. Five questions, top 3 chunks each")
retriever = get_retriever(k=3, store=store)
for n, (question, expected) in enumerate(QUESTIONS, 1):
    print(f"\nQ{n}: {question}")
    print(f"    I expect: {expected}")
    show(retriever.invoke(question))
print("\n-> Check by hand: is the right passage in the top result for at least 4 of the 5?")

# ---------------------------------------------------------------- 3
line("3. k=2 vs k=6")
question = QUESTIONS[1][0]
print(f"Question: {question}\n")
show(get_retriever(k=2, store=store).invoke(question), "k=2:")
print()
show(get_retriever(k=6, store=store).invoke(question), "k=6:")
print("\n-> Are chunks 3 to 6 still about the question, or just filler?")

# ---------------------------------------------------------------- 4
line("4. Normal search vs MMR (k=4)")
question = QUESTIONS[0][0]
print(f"Question: {question}\n")
normal = get_retriever(k=4, store=store).invoke(question)
mmr = get_retriever(k=4, search_type="mmr", store=store).invoke(question)
show(normal, "Normal (similarity):")
print()
show(mmr, "MMR (relevant but not repetitive):")
for name, docs in [("Normal", normal), ("MMR", mmr)]:
    places = {where(d) for d in docs}
    files = {where(d).split(" p.")[0] for d in docs}
    print(f"{name:>6}: {len(places)} different pages, from {len(files)} file(s)")

# ---------------------------------------------------------------- 5
line("5. Bonus: semantic search vs keyword search")
question = "How does the model decide which words matter most?"
print(f"Question: {question}\n")
show(get_retriever(k=3, store=store).invoke(question), "Semantic search (by meaning):")

all_chunks = store.get(include=["documents"])["documents"]
phrase = "words matter most"
hits = [c for c in all_chunks if phrase in c.lower()]
print(f'\nKeyword search for the exact words "{phrase}": {len(hits)} chunk(s) out of {len(all_chunks)}')
print("-> The books say 'attention', not 'words matter most', so a keyword search has")
print("   nothing to match. Did semantic search find a passage about attention?")
