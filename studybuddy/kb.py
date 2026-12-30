"""StudyBuddy's knowledge base (Days 9 and 10): split my notes, embed them, store them, search them.

On Day 8 StudyBuddy learned to READ my documents. But a whole PDF is too
big to search or to paste into a prompt. So today, two new steps:

    1. split_docs()      cut every Document into small chunks
                         (about 1000 characters each, with 200 of overlap)
    2. get_embeddings()  a free model that turns a piece of text into a
                         list of 384 numbers that capture its MEANING

Texts that mean similar things get similar numbers, even if they use
different words. "cosine similarity" is the score for how close two of
those number lists are: near 1 = very similar, near 0 = unrelated.

Day 10 adds the last two steps:

    3. build_index()     puts every chunk and its embedding into a Chroma
                         vector store, saved in the chroma_db/ folder
    4. get_retriever()   an object that takes a question and hands back
                         the chunks closest to it in meaning

Chroma runs on my laptop and keeps the index on disk, so the chunks are
embedded once and reused on every later run (no waiting, no duplicates).

The embedding model runs on my own laptop (no API key, no Groq limits).
The first time, it downloads the model (about 90 MB) and then reuses it.
"""
from pathlib import Path

import numpy as np
from langchain_text_splitters import RecursiveCharacterTextSplitter

# My choice after the Day 9 challenge (the reason is in daily/day09.md)
CHUNK_SIZE = 1000      # characters per chunk
CHUNK_OVERLAP = 200    # characters shared with the chunk before, so an idea cut at the edge isn't lost

# A small, free, local model from Hugging Face. It gives 384 numbers per text.
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

# Day 10: where the vector store lives. Both paths are worked out from this
# file, so it works the same from the terminal and from the Streamlit app.
PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"
PERSIST_DIR = PROJECT_DIR / "chroma_db"  # in .gitignore, it's rebuilt from data/ on any laptop
COLLECTION = "studybuddy"
DEFAULT_K = 4  # how many chunks a search returns unless I ask for another number


def make_splitter(chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP):
    """The text splitter. It tries to cut on paragraphs first, then lines,
    then sentences/words, and only cuts in the middle of a word if it has to."""
    return RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        add_start_index=True,  # remember where in the page each chunk started
    )


def split_docs(docs, chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP):
    """Cut Documents into chunks. Each chunk keeps its metadata (file, page)
    and gets a start_index, so later StudyBuddy can say where an answer came from."""
    return make_splitter(chunk_size, chunk_overlap).split_documents(docs)


_embeddings = None  # loaded once, then reused (loading the model takes a few seconds)


def get_embeddings():
    """The free local embedding model (all-MiniLM-L6-v2)."""
    global _embeddings
    if _embeddings is None:
        # imported here so the rest of StudyBuddy still works if this isn't installed yet
        from langchain_huggingface import HuggingFaceEmbeddings

        _embeddings = HuggingFaceEmbeddings(
            model_name=EMBEDDING_MODEL,
            model_kwargs={"device": "cpu"},
        )
    return _embeddings


def cosine(x, y):
    """Cosine similarity: how close two embeddings point in the same direction.
    1 = same meaning, 0 = nothing in common."""
    x, y = np.asarray(x), np.asarray(y)
    return float(np.dot(x, y) / (np.linalg.norm(x) * np.linalg.norm(y)))


def ends_mid_sentence(text):
    """True if a chunk stops in the middle of a sentence
    (it doesn't end with . ! ? or a closing quote/bracket)."""
    text = text.rstrip()
    return bool(text) and text[-1] not in '.!?:"\')]”’'


# ---------------------------------------------------------------- Day 10


def get_store(persist_directory=PERSIST_DIR):
    """Open the Chroma vector store saved in chroma_db/ (Chroma creates it the first time)."""
    # imported here so Days 1 to 9 still run before langchain-chroma is installed
    from langchain_chroma import Chroma

    return Chroma(
        collection_name=COLLECTION,
        embedding_function=get_embeddings(),
        persist_directory=str(persist_directory),  # saved to disk, so it survives between runs
    )


def count_chunks(store):
    """How many chunks are in the store."""
    return len(store.get(include=[])["ids"])


def build_index(folder=DATA_DIR, persist_directory=PERSIST_DIR, rebuild=False, verbose=True):
    """Fill the vector store with my chunks, but only if it is empty.

    First run:  load data/ -> split into chunks -> embed -> save in chroma_db/
    Later runs: the store already has chunks, so nothing is added again
                (no duplicates, and no waiting for the embeddings).
    rebuild=True empties the store first, for when I add or change files in data/.
    """
    store = get_store(persist_directory)
    if rebuild:
        store.reset_collection()

    if store.get(limit=1)["ids"]:  # something is already in there
        if verbose:
            print(f"Vector store already has {count_chunks(store)} chunks, reusing it (nothing added).")
        return store

    from studybuddy.loaders import load_all  # Day 8

    chunks = split_docs(load_all(folder))
    if verbose:
        print(f"Empty vector store: embedding {len(chunks)} chunks and saving them to {Path(persist_directory).name}/ ...")
    store.add_documents(chunks)
    if verbose:
        print(f"Done. {count_chunks(store)} chunks saved.")
    return store


def get_retriever(k=DEFAULT_K, search_type="similarity", store=None):
    """A retriever: give it a question with .invoke(question), get back the k best chunks.

    search_type="similarity"  the k chunks closest in meaning (can repeat the same idea)
    search_type="mmr"         relevant but not repetitive: it looks at more candidates
                              (fetch_k) and skips chunks that say the same thing again
    """
    store = store or build_index(verbose=False)
    search_kwargs = {"k": k}
    if search_type == "mmr":
        search_kwargs["fetch_k"] = max(20, k * 5)  # candidates MMR chooses from
    return store.as_retriever(search_type=search_type, search_kwargs=search_kwargs)


def where(doc):
    """Short "file, page" label for a chunk, like "transformer.pdf p.3".

    PyPDFLoader counts pages from 0, so I add 1 to match the page number in a PDF viewer.
    Text files have no pages, so they show just the file name."""
    name = Path(doc.metadata.get("source", "?")).name
    page = doc.metadata.get("page")
    return f"{name} p.{page + 1}" if isinstance(page, int) else name
