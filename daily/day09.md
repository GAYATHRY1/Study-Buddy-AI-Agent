# Day 9: Splitting my notes and turning text into embeddings

**The big idea:** before StudyBuddy can find the right passage in my notes, it has to do two things. Cut my documents into small chunks, and turn each chunk into numbers that capture its meaning (embeddings). Tomorrow those go into a vector store.

**What I learned:**
- **Why chunks:** a whole PDF is too big to search or paste into a prompt. Small pieces are easier to search and fit in the prompt.
- **RecursiveCharacterTextSplitter** tries to cut on paragraphs first, then lines, then words, and only cuts mid-word if it really has to.
- **Overlap:** each chunk repeats a bit of the one before, so an idea that sits right on the edge isn't lost.
- **Embeddings:** a list of numbers that represents the meaning of a text. My model (all-MiniLM-L6-v2, free, runs on my laptop) gives **384 numbers** per sentence. Similar meaning, similar numbers.
- **Cosine similarity:** a score for how close two embeddings are. Near 1 = same meaning, near 0 = nothing in common. It can even go slightly negative.

## Part 1: three chunk sizes

All my documents in `data/`: 111 Documents, 362,148 characters (3 Wikipedia PDFs + my own notes file). Overlap was 20% of the chunk size each time.

| Chunk size | Overlap | Chunks | Avg length | Chunks ending mid-sentence |
|---|---|---|---|---|
| 300 | 60 | 1,492 | 249 | 982 (66%) |
| 1000 | 200 | 478 | 878 | 304 (64%) |
| 2000 | 400 | 267 | 1,561 | 151 (57%) |

**Do chunks cut sentences in half?** In my own notes file, no. At all three sizes the first chunk ended cleanly at the end of a sentence, because my notes have short paragraphs and the splitter cuts on those first.

In the PDFs, yes, a lot. The PDFs were printed from Wikipedia, so they have a line break every few words, and the splitter happily cuts on those. My "mid-sentence" count is rough though: headings and tables (like "Evaluation Perplexity Measures") also count because they don't end with a full stop. Bigger chunks cut fewer times, simply because there are fewer edges.

**My chunk size: 1000 with 200 overlap.**
- 300 is too small. 1,492 chunks, and a lot of them are just a heading or half a thought, so a search could find a piece with no real answer in it.
- 2000 is too big. Each chunk mixes several ideas, so the search is less precise, and every chunk I send to the model later uses more of my free Groq tokens.
- 1000 sits in the middle: 478 chunks, about one or two paragraphs each, enough to hold one full idea. It's also what the Day 9 page suggests starting with.

## Part 2: embedding six sentences

Three about my topic (generative AI) and three about something unrelated:

1. (AI) A large language model predicts the next token in a sentence.
2. (AI) Transformers use attention to work out which words matter most.
3. (AI) ChatGPT learned to write by reading huge amounts of text.
4. (other) Idli and sambar make a great South Indian breakfast.
5. (other) Chennai gets heavy rain during the northeast monsoon.
6. (other) The cricket match was stopped because of rain.

| Score | Pair | Type |
|---|---|---|
| 0.428 | 1 - 2 | both AI |
| 0.369 | 5 - 6 | both other |
| 0.348 | 1 - 3 | both AI |
| 0.272 | 2 - 3 | both AI |
| 0.208 | 4 - 5 | both other |
| 0.082 | 3 - 4 | mixed |
| 0.077 | 4 - 6 | both other |
| 0.051 | 3 - 5 | mixed |
| 0.047 | 1 - 6 | mixed |
| 0.045 | 1 - 4 | mixed |
| 0.042 | 3 - 6 | mixed |
| 0.003 | 1 - 5 | mixed |
| -0.012 | 2 - 6 | mixed |
| -0.016 | 2 - 4 | mixed |
| -0.033 | 2 - 5 | mixed |

**Did related sentences score higher?** Yes. AI-AI pairs averaged **0.349**, AI-other pairs only **0.023**. Every AI-AI pair beat every mixed pair.

**The surprising pairs:**
- **Rain beat AI.** "Chennai gets heavy rain..." and "The cricket match was stopped because of rain" scored **0.369**, higher than two of my AI pairs. Monsoon and cricket have nothing to do with each other, but both sentences are about rain, and the model picked that up.
- **Transformers vs ChatGPT only got 0.272**, the lowest AI pair, even though ChatGPT is literally built on transformers. The model only sees what the sentences say, and one talks about attention while the other talks about reading text. It doesn't "know" the connection unless the words point to it.
- **Idli and Chennai rain got 0.208.** Probably because both are about South India.

So embeddings match on meaning, but on whatever meaning is actually in the sentence, not on background knowledge I have in my head.

## What I built today
- `studybuddy/kb.py`: `split_docs(docs)` (1000 characters, 200 overlap, keeps the file and page in the metadata) and `get_embeddings()` (free local Hugging Face model, loaded once and reused), plus a `cosine()` helper
- `day09_challenge.py`: splits everything at 300 / 1000 / 2000, shows where chunks stop, embeds the six sentences and prints every pair's score
- `requirements.txt`: added `langchain-text-splitters`, `langchain-huggingface`, `sentence-transformers` and `numpy`

**Small hiccup:** the install line on the Day 9 page didn't include `sentence-transformers`, and `langchain-huggingface` needs it for local embeddings, so I added it. The first run downloaded the model (about 90 MB) and showed a Windows warning about "symlinks", which is harmless.

**No Groq calls today**, the embedding model runs fully on my laptop, so no rate limits.
