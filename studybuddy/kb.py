"""StudyBuddy's knowledge base, part 1 (Day 9): split my notes and embed them.

On Day 8 StudyBuddy learned to READ my documents. But a whole PDF is too
big to search or to paste into a prompt. So today, two new steps:

    1. split_docs()      cut every Document into small chunks
                         (about 1000 characters each, with 200 of overlap)
    2. get_embeddings()  a free model that turns a piece of text into a
                         list of 384 numbers that capture its MEANING

Texts that mean similar things get similar numbers, even if they use
different words. "cosine similarity" is the score for how close two of
those number lists are: near 1 = very similar, near 0 = unrelated.

Tomorrow (Day 10) these chunks and embeddings go into a vector store,
so StudyBuddy can find the right passage in my notes by meaning.

The embedding model runs on my own laptop (no API key, no Groq limits).
The first time, it downloads the model (about 90 MB) and then reuses it.
"""
import numpy as np
from langchain_text_splitters import RecursiveCharacterTextSplitter

# My choice after the Day 9 challenge (the reason is in daily/day09.md)
CHUNK_SIZE = 1000      # characters per chunk
CHUNK_OVERLAP = 200    # characters shared with the chunk before, so an idea cut at the edge isn't lost

# A small, free, local model from Hugging Face. It gives 384 numbers per text.
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"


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
