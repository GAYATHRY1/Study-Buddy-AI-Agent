"""StudyBuddy's document loaders (Day 8).

Until today StudyBuddy only knew what the model learned in training.
From today it can read my own material: PDFs, text files and web pages.

A loader turns a file or a web page into LangChain Documents. A Document
is just two things:
    page_content  the text itself
    metadata      information about it, like {"source": "data/x.pdf", "page": 0}

How many Documents you get depends on the loader:
    PDF        one Document per page
    text file  one Document for the whole file
    web page   one Document for the whole page

    load_all("data")  ->  every PDF and text file in my data/ folder, as Documents
"""
import os
from pathlib import Path

# WebBaseLoader warns if no "user agent" is set (it's how a website knows
# who is asking for the page). Setting one here keeps the output clean.
os.environ.setdefault("USER_AGENT", "StudyBuddy/0.2 (14 Days of AI Agents challenge)")

import bs4  # noqa: E402  (beautifulsoup4: reads the HTML of a web page)
from langchain_community.document_loaders import PyPDFLoader, TextLoader, WebBaseLoader  # noqa: E402

# Files in data/ that are notes about the folder, not study material
SKIP_FILES = {"README.md"}


def load_pdf(path):
    """One Document per PDF page. metadata has the file and the page number (page 0 = first page)."""
    return PyPDFLoader(str(path)).load()


def load_text(path):
    """One Document for the whole text file."""
    return TextLoader(str(path), encoding="utf-8").load()


def load_web(url):
    """One Document for the whole web page.

    On Wikipedia I only keep the article itself (the part with id
    "mw-content-text"), so the menus and side links don't end up in my text.
    """
    if "wikipedia.org" in url:
        only_article = bs4.SoupStrainer(id="mw-content-text")
        return WebBaseLoader(url, bs_kwargs={"parse_only": only_article}).load()
    return WebBaseLoader(url).load()


def load_file(path):
    """Load one PDF or text file, picking the right loader from the file ending."""
    path = Path(path)
    if path.suffix.lower() == ".pdf":
        return load_pdf(path)
    if path.suffix.lower() in {".txt", ".md"}:
        return load_text(path)
    raise ValueError(f"I can only read .pdf, .txt and .md files, not {path.name}")


def note_files(folder="data"):
    """The PDF and text files in the folder, sorted by name."""
    folder = Path(folder)
    return sorted(
        p
        for p in folder.iterdir()
        if p.suffix.lower() in {".pdf", ".txt", ".md"} and p.name not in SKIP_FILES
    )


def load_all(folder="data"):
    """Load every PDF and text file in the folder and return all the Documents in one list."""
    docs = []
    for path in note_files(folder):
        docs.extend(load_file(path))
    return docs


def describe(docs, label="documents"):
    """Print how many Documents there are and the metadata of the first one."""
    total_chars = sum(len(d.page_content) for d in docs)
    print(f"{label}: {len(docs)} Document(s), {total_chars:,} characters in total")
    if docs:
        print(f"  first one's metadata: {short_metadata(docs[0].metadata)}")


def short_metadata(metadata):
    """The useful bits of the metadata (PDFs carry a lot of extra fields)."""
    keep = ("source", "page", "page_label", "total_pages", "title")
    return {k: v for k, v in metadata.items() if k in keep}
