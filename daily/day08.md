# Day 8: StudyBuddy reads my own documents

**The big change:** until today StudyBuddy only knew what the model learned in training. Now it can read my own stuff: PDFs, web pages and text files.

**What I learned:**
- A **Document** in LangChain is just two things: the text (`page_content`) and info about it (`metadata`, like which file and which page).
- A **loader** turns a file or a web page into Documents. A PDF gives one Document per page, a text file or a web page gives one Document for the whole thing.
- You can't always paste a whole book into one prompt. There's the context window, every token costs time, and my free Groq plan has a tokens-per-minute limit.
- **Stuff** summary: put all the text into one prompt. Good for short text.
- **Map-reduce** summary: summarise each part ("map"), then summarise the summaries ("reduce"). Good for long text.

## What I loaded

| What | Loader | Documents | Characters |
|---|---|---|---|
| Large language model PDF (Wikipedia) | PyPDFLoader | 39 (one per page) | 126,059 |
| Prompt engineering web page (Wikipedia) | WebBaseLoader | 1 | 48,899 |
| My own week 1 notes (`my-genai-notes.txt`) | TextLoader | 1 | 2,965 |
| Everything in `data/` with `load_all()` | all of the above | 111 | 362,148 |

The PDF metadata even had the title, the total pages and the page number: `{'title': 'Large language model - Wikipedia', 'source': 'data/large-language-model.pdf', 'total_pages': 39, 'page': 0, 'page_label': '1'}`

For the web page I only kept the article part of Wikipedia, so the menus and side links don't end up in my text.

## Stuff vs map-reduce

**Stuff, on the Prompt engineering web page:** 1 model call, 0.9 seconds. But it only read the first 8,000 of 48,899 characters, so about a sixth of the page. Its 5 bullets were good (prompt engineering, context engineering, few-shot and chain-of-thought, RAG, and how a tiny wording change can shift accuracy by over 40%), but anything further down the page just never got seen.

**Map-reduce, on the first 6 pages of the LLM PDF:** the 6 pages were grouped into 3 parts, so 3 "map" calls + 1 "reduce" call = 4 calls, 2.5 seconds. Every one of those 6 pages got read. The final summary covered what LLMs are, the history from n-grams to transformers (BERT, GPT-2/3/4), open-weight vs API-only models, how training works (tokens, data cleaning, pre-training, RLHF) and running them locally vs on servers.

| | Stuff | Map-reduce |
|---|---|---|
| Model calls | 1 | 4 |
| Time | 0.9s | 2.5s |
| Read everything I gave it? | no, only the first 8,000 characters | yes, all 6 pages |
| More complete? | | ✅ |
| Faster? | ✅ | |

**My answer to the challenge:** map-reduce was more complete, stuff was faster. Stuff is fine for short text like my own notes, but for a long document it quietly skips everything after the cut-off, and the summary still sounds confident, so you'd never know.

**Something I noticed:** the part summaries had little details (like how much it cost to train GPT-2 and PaLM) that didn't make it into the final summary. The "reduce" step has to squeeze 15 bullets into 5, so some detail always gets lost.

**Why only 6 pages?** My Wikipedia PDFs are 29 to 42 pages long, and the last pages are mostly references. Summarising all of them would use a lot of my free daily tokens, so StudyBuddy reads the first 6 pages by default. I can change that number.

## What I built today
- `studybuddy/loaders.py`: `load_all("data")` loads every PDF and text file in my data folder, plus `load_pdf`, `load_text` and `load_web`
- `studybuddy/chains.py`: `summarise_chain`, plus `stuff_summary()` and `map_reduce_summary()`
- `app.py`: a new "My notes" section in the sidebar. Pick a file, choose how many PDF pages to read, press **Summarise my notes**
- `day08_challenge.py`: loads all three documents, prints their metadata and runs both summaries with timings
- `data/my-genai-notes.txt`: my own notes from week 1, so StudyBuddy has a text file to read too
