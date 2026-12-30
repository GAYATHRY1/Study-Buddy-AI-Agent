# Day 10: Vector stores and retrievers

**The big idea:** yesterday I cut my notes into chunks and turned them into embeddings. Today those go into a vector store (Chroma), so StudyBuddy can take a question and pull out the closest chunks by meaning, in a blink.

**What I learned:**
- **Vector store:** a database for embeddings. Chroma and FAISS run on my laptop, Pinecone and Astra DB run in the cloud. I used Chroma.
- **Saving to disk:** with `persist_directory`, the index lives in a `chroma_db/` folder. The first run took **119 seconds** to embed my **478 chunks**. After that it just reuses the folder, no re-embedding. (`chroma_db/` is in `.gitignore`, anyone can rebuild it from `data/`.)
- **Retriever:** a small object you hand a question to and get the best chunks back. `k` is how many chunks it returns.
- **MMR:** picks chunks that are relevant but not repeating each other.

## Five questions (top 3 chunks each)

| # | Question | Where I expected it | Did the right chunk come back? |
|---|---|---|---|
| 1 | Why does an LLM sometimes make up facts that are not true? | LLM PDF, hallucination | Yes. All 3 from the LLM PDF, the hallucination definition was #3 (page 14) |
| 2 | How does a transformer know the order of the words in a sentence? | Transformer PDF, positional encoding | **No.** #1 was a line from the reference list. The real answer (page 1) only showed up at #4 with k=6 |
| 3 | What are deepfakes and why are people worried about them? | Generative AI PDF, deepfakes | Yes, #1, page 12, the chunk with the deepfakes definition |
| 4 | How is a model taught to follow instructions after pre-training? | LLM PDF or my notes | Yes, #2, page 5 ("Before being fine-tuned, most LLMs are next-token predictors...") |
| 5 | What is the difference between running a model on Groq and on Ollama? | My notes | Yes, #1, my-genai-notes.txt |

**Score: 4 out of 5.** The challenge asked for at least 4, so that's a pass.

**Why Q2 missed:** my PDFs are printed Wikipedia pages, and the last pages are long reference lists. Those chunks are packed with titles full of the same words ("transformer", "language models"), so they look very close to my question even though they don't answer it. 3 of my 5 questions had at least one reference-list chunk in the top 3. Something to fix later, maybe by dropping the reference pages before indexing.

## k=2 vs k=6
Same question as Q2. With k=2 I got two reference-list chunks, nothing useful. With k=6 the right passage came in at #4 ("Because self-attention is permutation-equivariant, transformers typically add... positional encodings"). So a bigger k gives the answer a better chance to show up, but it also brings more noise, and every extra chunk is more text to send to the model tomorrow.

## Normal search vs MMR (k=4)
Question 1 again.
- Normal: 4 chunks from 3 different pages (two from page 14), one of them about electricity use, not really on topic.
- MMR: 4 chunks from 4 different pages, no repeats, including one on the safety measures LLM apps add.

MMR gave more variety. For a study helper that's handy, but it can also push out the single best chunk, so I'll keep normal search as the default and try MMR when answers feel repetitive.

## Bonus: semantic vs keyword
I asked "How does the model decide which words matter most?". A keyword search for "words matter most" found **0 of 478 chunks**, my books never use those words. Semantic search did bring back chunks, but honestly not the attention passage I was hoping for. Q3 is a better example: I asked why people are "worried" about deepfakes and it found the chunk that talks about "concerns", different words, same meaning.

## What I built today
- `studybuddy/kb.py`: `build_index()` (embeds and saves only when the store is empty, so no duplicates, `rebuild=True` to start fresh after changing `data/`), `get_retriever(k, search_type)` (normal or MMR), and a `where()` helper that prints "file p.N"
- `day10_challenge.py`: builds the store, asks the five questions, compares k=2 vs k=6 and normal vs MMR, plus the keyword check
- `requirements.txt`: added `langchain-chroma`

No Groq calls today, everything ran on my laptop.
