"""Day 9 challenge: split my documents and turn text into embeddings.

    1. Split everything in data/ with chunk sizes 300, 1000 and 2000
       -> how many chunks each, and how many stop in the middle of a sentence
    2. Embed six sentences: three about generative AI, three about other things
    3. Print the cosine similarity of every pair, highest first
    4. Check that the related sentences score higher

Run it from the project folder:
    python day09_challenge.py
(on my laptop: ..\\.venv\\Scripts\\python.exe day09_challenge.py)

The first run downloads the embedding model, so give it a few minutes.
No Groq calls today, so no rate limits either.
"""
from itertools import combinations

from studybuddy.kb import cosine, ends_mid_sentence, get_embeddings, split_docs
from studybuddy.loaders import load_all

# Overlap = 20% of the chunk size for every test (1000 -> 200, like the Day 9 page says)
CHUNK_SIZES = [300, 1000, 2000]

# Three about my topic (generative AI) and three about something unrelated
SENTENCES = [
    ("AI", "A large language model predicts the next token in a sentence."),
    ("AI", "Transformers use attention to work out which words matter most."),
    ("AI", "ChatGPT learned to write by reading huge amounts of text."),
    ("other", "Idli and sambar make a great South Indian breakfast."),
    ("other", "Chennai gets heavy rain during the northeast monsoon."),
    ("other", "The cricket match was stopped because of rain."),
]


def line(title):
    print("\n" + "=" * 70 + f"\n{title}\n" + "=" * 70)


# ---------------------------------------------------------------- 1
line("1. Splitting everything in data/ with three chunk sizes")
docs = load_all("data")
total_chars = sum(len(d.page_content) for d in docs)
print(f"{len(docs)} Documents, {total_chars:,} characters in total\n")

print(f"{'chunk size':>10} | {'overlap':>7} | {'chunks':>6} | {'avg length':>10} | {'end mid-sentence*':>17}")
print("-" * 64)
examples = {}
for size in CHUNK_SIZES:
    chunks = split_docs(docs, chunk_size=size, chunk_overlap=size // 5)
    cut = [c for c in chunks if ends_mid_sentence(c.page_content)]
    avg = sum(len(c.page_content) for c in chunks) / len(chunks)
    print(f"{size:>10} | {size // 5:>7} | {len(chunks):>6} | {avg:>10.0f} | {len(cut):>5} ({len(cut) / len(chunks):.0%})")
    examples[size] = (chunks, cut)
print("* a chunk counts if it doesn't end with . ! ? or a bracket. PDF headings and tables count too,")
print("  and my PDFs have a line break every few words, so this is a rough number.")



def tail(text, n=90):
    """The last n characters of a chunk, on one line."""
    return "..." + " ".join(text.split())[-n:]


print("\nWhere does the first chunk of my own notes file stop?")
for size in CHUNK_SIZES:
    chunks, cut = examples[size]
    notes = [c for c in chunks if c.metadata.get("source", "").endswith(".txt")]
    first = notes[0] if notes else chunks[0]
    verdict = "cut mid-sentence" if ends_mid_sentence(first.page_content) else "ends cleanly"
    print(f"  {size:>4}: '{tail(first.page_content)}'  ({verdict})")

print("\nAn example from the PDFs that stops mid-sentence:")
for size in CHUNK_SIZES:
    chunks, cut = examples[size]
    pdf_cut = [c for c in cut if c.metadata.get("source", "").endswith(".pdf")]
    if pdf_cut:
        print(f"  {size:>4}: '{tail(pdf_cut[len(pdf_cut) // 2].page_content)}'")

# ---------------------------------------------------------------- 2
line("2. Embedding six sentences")
emb = get_embeddings()
vectors = emb.embed_documents([text for _, text in SENTENCES])
print(f"Each sentence became a list of {len(vectors[0])} numbers. The first 5 of sentence 1:")
print([round(float(v), 3) for v in vectors[0][:5]])

# ---------------------------------------------------------------- 3
line("3. Cosine similarity of every pair (highest first)")
pairs = []
for i, j in combinations(range(len(SENTENCES)), 2):
    (kind_a, a), (kind_b, b) = SENTENCES[i], SENTENCES[j]
    if kind_a == kind_b == "AI":
        kind = "both AI"
    elif kind_a == kind_b:
        kind = "both other"
    else:
        kind = "mixed"
    pairs.append((cosine(vectors[i], vectors[j]), i + 1, j + 1, kind))

pairs.sort(reverse=True)
print(f"{'score':>6} | pair  | {'type':<10}")
print("-" * 30)
for score, i, j, kind in pairs:
    print(f"{score:>6.3f} | {i} - {j} | {kind:<10}")

print("\nThe sentences:")
for number, (kind, text) in enumerate(SENTENCES, start=1):
    print(f"  {number}. ({kind}) {text}")

# ---------------------------------------------------------------- 4
line("4. Do related sentences score higher?")
ai_pairs = [p[0] for p in pairs if p[3] == "both AI"]
mixed_pairs = [p[0] for p in pairs if p[3] == "mixed"]
ai_avg = sum(ai_pairs) / len(ai_pairs)
mixed_avg = sum(mixed_pairs) / len(mixed_pairs)
print(f"Average for the AI-AI pairs:    {ai_avg:.3f}")
print(f"Average for the AI-other pairs: {mixed_avg:.3f}")
if min(ai_pairs) > max(mixed_pairs):
    print("Yes: every AI-AI pair scored higher than every mixed pair.")
elif ai_avg > mixed_avg:
    print("Mostly yes: AI-AI pairs score higher on average, but not every single one.")
else:
    print("Surprise: the mixed pairs scored as high as the AI pairs. Worth a look!")
