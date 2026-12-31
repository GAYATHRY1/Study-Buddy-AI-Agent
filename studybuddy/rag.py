"""StudyBuddy answers from MY notes, and shows where the answer came from (Day 11).

Until today the model answered from memory, like a closed-book exam.
RAG turns it into an open-book exam: before answering, StudyBuddy looks up
the right pages in my notes and reads them.

RAG in three steps:
    1. Retrieve   find the chunks closest to my question (the Day 10 retriever)
    2. Augment    paste those chunks into the prompt as "context"
    3. Generate   the model writes the answer from that context only

Two rules make it honest:
    - Grounding: answer ONLY from the context, not from what the model "knows"
    - If the notes don't cover it, say "I don't know from these notes."
And every chunk is labelled with its file and page, like [transformer.pdf p.3],
so the answer can name its sources and I can open the page and check.
"""
import re

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda, RunnableParallel, RunnablePassthrough

from studybuddy.kb import DEFAULT_K, get_retriever, where
from studybuddy.llm import get_llm

RAG_K = DEFAULT_K  # how many chunks go into the prompt (4)
DONT_KNOW = "I don't know from these notes."

# The starter prompt from the challenge page, plus two lines I added so the
# sources come out in the same [file p.N] form as the labels on the chunks.
rag_prompt = ChatPromptTemplate.from_messages([
    ("system",
     "Answer only from the context below. If the answer is not in it, "
     f"say \"{DONT_KNOW}\" End with the sources you used.\n"
     "Write each source exactly as it is written in the square brackets, "
     "for example [transformer.pdf p.3]. If you don't know, don't list any sources.\n\n"
     "Context:\n{context}"),
    ("human", "{question}"),
])


def format_docs(docs):
    """Glue the chunks into one block of text, each with its [file p.N] label on top.

    I use where() from Day 10 instead of the raw metadata, because PyPDFLoader
    counts pages from 0. where() adds 1, so "p.3" is page 3 in my PDF viewer.
    """
    return "\n\n".join(f"[{where(d)}]\n{d.page_content}" for d in docs)


_retriever = None  # opened once, then reused (opening chroma_db/ loads the embedding model)


def retrieve(question):
    """Step 1: the k chunks closest in meaning to the question."""
    global _retriever
    if _retriever is None:
        _retriever = get_retriever(k=RAG_K)
    return _retriever.invoke(question)


# temperature 0: for answers from my notes I want steady, not creative
llm = get_llm(temperature=0)
answer_chain = rag_prompt | llm | StrOutputParser()  # steps 2 and 3

# The chain from the challenge page: question in, answer (as text) out
rag_chain = (
    {"context": RunnableLambda(retrieve) | format_docs, "question": RunnablePassthrough()}
    | answer_chain
)

# Same thing, but it also hands back the chunks it used, so the app can show them.
# It searches only once and sends those same chunks to the model.
rag_chain_with_sources = RunnableParallel(
    docs=RunnableLambda(retrieve), question=RunnablePassthrough()
).assign(
    answer=RunnableLambda(lambda x: {"context": format_docs(x["docs"]), "question": x["question"]})
    | answer_chain
)

# For comparison: the plain model with no notes at all (closed book)
closed_book_chain = ChatPromptTemplate.from_messages([("human", "{question}")]) | llm | StrOutputParser()


def ask(question):
    """Ask my notes. Returns {"answer": text, "docs": the chunks it read, "question": ...}."""
    return rag_chain_with_sources.invoke(question)


def said_dont_know(answer):
    """True if StudyBuddy said it doesn't know (straight or curly apostrophe)."""
    return "i don't know" in answer.lower().replace("\u2019", "'")


def cited_sources(answer, docs):
    """The [file p.N] labels of the chunks it read that the answer actually names.

    An empty list means the answer named no real source, or one it never read."""
    text = answer.replace("\u2011", "-")  # some models write a non-breaking hyphen in file names
    labels = dict.fromkeys(where(d) for d in docs)  # each label once, in order
    # (?!\d) so "transformer.pdf p.1" doesn't count as found inside "transformer.pdf p.10"
    return [label for label in labels if re.search(re.escape(label) + r"(?!\d)", text)]
