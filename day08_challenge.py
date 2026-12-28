"""Day 8 challenge: load my own documents and summarise them.

    1. Load one PDF, one web page and one text file
    2. Print how many Documents each one gives and their metadata
    3. Summarise the web page with STUFF (everything in one prompt)
    4. Summarise the PDF with MAP-REDUCE (each part, then the summaries)
    5. Time both, so I can compare them in daily/day08.md

Run it from the project folder:
    python day08_challenge.py
(on my laptop: ..\\.venv\\Scripts\\python.exe day08_challenge.py)

Optional: a different PDF and how many of its pages to summarise
    python day08_challenge.py data/transformer.pdf 4
"""
import sys
import time

from studybuddy.chains import map_reduce_summary, stuff_summary, make_parts
from studybuddy.loaders import describe, load_pdf, load_text, load_web, load_all

PDF_PATH = sys.argv[1] if len(sys.argv) > 1 else "data/large-language-model.pdf"
PDF_PAGES = int(sys.argv[2]) if len(sys.argv) > 2 else 6  # free tier: keep it small
WEB_URL = "https://en.wikipedia.org/wiki/Prompt_engineering"
TEXT_PATH = "data/my-genai-notes.txt"


def line(title):
    print("\n" + "=" * 70 + f"\n{title}\n" + "=" * 70)


# ---------------------------------------------------------------- 1 and 2
line("1. Loading my three documents")
pdf_pages = load_pdf(PDF_PATH)
describe(pdf_pages, f"PDF ({PDF_PATH})")

web_docs = load_web(WEB_URL)
describe(web_docs, f"Web page ({WEB_URL})")

text_docs = load_text(TEXT_PATH)
describe(text_docs, f"Text file ({TEXT_PATH})")

all_docs = load_all("data")
describe(all_docs, "Everything in data/ with load_all()")

# ---------------------------------------------------------------- 3
line("2. STUFF summary of the web page (everything in one prompt)")
start = time.time()
web_summary = stuff_summary(web_docs)  # only the first 8,000 characters fit
stuff_seconds = time.time() - start
print(web_summary)
web_chars = len(web_docs[0].page_content)
print(f"\n-> 1 model call, {stuff_seconds:.1f}s. It read {min(web_chars, 8000):,} of {web_chars:,} characters.")

# ---------------------------------------------------------------- 4
line(f"3. MAP-REDUCE summary of the PDF (first {PDF_PAGES} pages)")
parts = make_parts(pdf_pages, max_pages=PDF_PAGES)
print(f"{PDF_PAGES} pages grouped into {len(parts)} parts, so {len(parts)} 'map' calls + 1 'reduce' call\n")
start = time.time()
pdf_summary, part_summaries = map_reduce_summary(pdf_pages, max_pages=PDF_PAGES)
map_reduce_seconds = time.time() - start
for number, summary in enumerate(part_summaries, start=1):
    print(f"--- part {number} summary ---\n{summary}\n")
print("--- FINAL summary (the summary of the summaries) ---")
print(pdf_summary)
print(f"\n-> {len(parts) + 1} model calls, {map_reduce_seconds:.1f}s")

# ---------------------------------------------------------------- 5
line("4. Stuff vs map-reduce")
print(f"Stuff:      1 call,  {stuff_seconds:.1f}s (but it only saw the start of the page)")
print(f"Map-reduce: {len(parts) + 1} calls, {map_reduce_seconds:.1f}s (but it read all {PDF_PAGES} pages I gave it)")
