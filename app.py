"""StudyBuddy, the web app (Day 7, my notes on Day 8, Ask my notes on Day 11).

Everything from Days 2 to 6, now in a real web page instead of the terminal:
    - Chat:        the Day 6 chat with memory and the StudyBuddy persona
    - Explain:     the Day 4 study_chain (explanation + 3 revision points)
    - Flashcards:  the Day 5 make_flashcards, each card in a click-to-open box
    - My notes:    Day 8, pick a file from data/ and press "Summarise my notes"
    - Ask my notes: Day 11, the chat box answers ONLY from my notes (RAG) and
                   shows the file and page of each source in an expander

Run it with:
    streamlit run app.py
(on my laptop: ..\\.venv\\Scripts\\python.exe -m streamlit run app.py)

How Streamlit works, in one line: every time I click or type, the WHOLE
file runs again from the top. So anything that has to survive between
clicks (like the chat history) lives in st.session_state, which Streamlit
keeps for me.

My Groq key is NOT in this file. It stays in .env, and studybuddy/llm.py
reads it from there.
"""
import streamlit as st

from studybuddy.chains import DEFAULT_MAX_PAGES, LEVELS, STUDY_SUBJECT, make_flashcards, study_chain, summarise_docs
from studybuddy.chat import chat, new_history
from studybuddy.kb import where
from studybuddy.loaders import load_file, note_files
from studybuddy.rag import ask, cited_sources, said_dont_know

st.set_page_config(page_title="StudyBuddy", page_icon="📚")

# ---------------------------------------------------------------------------
# Memory that survives between clicks
# ---------------------------------------------------------------------------
# history:  what the model gets each turn (persona + last few messages, trimmed by chat.py)
# messages: everything I see on screen (never trimmed, so the page shows the whole chat)
# result:   the latest Explain or Flashcards answer from the sidebar
if "history" not in st.session_state:
    st.session_state.history = new_history()
if "messages" not in st.session_state:
    st.session_state.messages = []
if "result" not in st.session_state:
    st.session_state.result = None

# ---------------------------------------------------------------------------
# Sidebar: Explain and Flashcards
# ---------------------------------------------------------------------------
with st.sidebar:
    # Day 11: what the chat box at the bottom does
    mode = st.radio(
        "Chat box mode",
        ["Chat", "Ask my notes"],
        help="Chat: the normal StudyBuddy chat. Ask my notes: answers only from the files in data/, with sources.",
    )

    st.divider()
    st.header("Study tools")
    topic = st.text_input("Topic", placeholder="e.g. tokens, embeddings, RLHF")
    level = st.selectbox("Level", LEVELS, index=1)  # school, college or professional
    explain_clicked = st.button("Explain", width="stretch")
    cards_clicked = st.button("Flashcards", width="stretch")

    st.divider()
    st.header("My notes")
    files = note_files("data")
    chosen = st.selectbox("File from data/", files, format_func=lambda path: path.name)
    max_pages = st.slider(
        "PDF pages to read", 1, 15, DEFAULT_MAX_PAGES,
        help="Fewer pages = faster, and kinder to the free Groq limits",
    )
    summary_clicked = st.button("Summarise my notes", width="stretch")

    st.divider()
    if st.button("Start a new chat", width="stretch"):
        st.session_state.history = new_history()
        st.session_state.messages = []
        st.session_state.result = None
        st.rerun()

    st.caption(f"StudyBuddy v0.2 · topic: {STUDY_SUBJECT}")

if explain_clicked or cards_clicked:
    if not topic.strip():
        st.sidebar.warning("Type a topic first.")
    else:
        try:
            if explain_clicked:
                with st.spinner(f"Explaining {topic}..."):
                    answer = study_chain.invoke({"topic": topic, "level": level})
                st.session_state.result = ("explain", topic, level, answer)
            else:
                with st.spinner(f"Making flashcards on {topic}..."):
                    cards = make_flashcards(topic, count=5, level=level)
                st.session_state.result = ("cards", topic, level, cards)
        except Exception as error:  # e.g. a 429 "rate limit" from the free tier
            st.sidebar.error(f"Something went wrong: {error}")

if summary_clicked:
    if chosen is None:
        st.sidebar.warning("Put a PDF or text file in the data/ folder first.")
    else:
        try:
            with st.spinner(f"Reading and summarising {chosen.name}..."):
                docs = load_file(chosen)
                summary, method, seconds = summarise_docs(docs, max_pages=max_pages)
            pages_read = min(len(docs), max_pages)
            st.session_state.result = ("summary", chosen.name, (method, seconds, pages_read, len(docs)), summary)
        except Exception as error:
            st.sidebar.error(f"Something went wrong: {error}")

# ---------------------------------------------------------------------------
# Main page
# ---------------------------------------------------------------------------
st.title("📚 StudyBuddy")
st.caption(f"My AI study buddy for {STUDY_SUBJECT}. Chat below, or use Explain, Flashcards and My notes on the left.")
if mode == "Ask my notes":
    st.info("Ask my notes is on: answers come only from the files in data/, with the file and page they came from.")

# The latest Explain or Flashcards answer, shown above the chat
if st.session_state.result:
    kind, shown_topic, shown_level, answer = st.session_state.result
    with st.container(border=True):
        if kind == "explain":
            st.subheader(f"Explain: {shown_topic} ({shown_level} level)")
            st.write(answer["explanation"])
            st.markdown("**Revision points**")
            st.markdown(answer["revision_points"])
        elif kind == "summary":
            method, seconds, pages_read, total_pages = shown_level
            st.subheader(f"Summary: {shown_topic}")
            st.caption(f"{method} summary of {pages_read} of {total_pages} page(s), {seconds:.1f}s")
            st.markdown(answer)
        else:
            st.subheader(f"Flashcards: {shown_topic} ({shown_level} level)")
            st.caption("Click a question to see the answer.")
            for number, card in enumerate(answer.cards, start=1):
                with st.expander(f"{number}. {card.question}"):
                    st.write(card.answer)
        if st.button("Hide this"):
            st.session_state.result = None
            st.rerun()



def show_sources(sources):
    """Day 11: the chunks an Ask my notes answer was built from, in a click-to-open box."""
    if not sources:
        return
    with st.expander(f"Sources ({len(sources)} chunks from my notes)"):
        for source in sources:
            tick = " ✅ named in the answer" if source["cited"] else ""
            st.markdown(f"**{source['label']}**{tick}")
            st.caption(source["text"][:400] + ("..." if len(source["text"]) > 400 else ""))


# The chat: show everything said so far
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])
        show_sources(message.get("sources"))

# New message from me
placeholder = "Ask a question about my notes" if mode == "Ask my notes" else "Ask me anything you are studying"
if prompt := st.chat_input(placeholder):
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.chat_message("user").write(prompt)
    sources = None
    with st.chat_message("assistant"):
        try:
            if mode == "Ask my notes":
                with st.spinner("Looking in my notes..."):
                    # Day 11 RAG: retrieve chunks -> put them in the prompt -> answer from them
                    result = ask(prompt)
                reply = result["answer"]
                cited = cited_sources(reply, result["docs"])
                sources = [
                    {"label": where(d), "text": " ".join(d.page_content.split()), "cited": where(d) in cited}
                    for d in result["docs"]
                ]
                if said_dont_know(reply):
                    st.caption("My notes don't cover this one. The chunks below were the closest it found.")
            else:
                with st.spinner("Thinking..."):
                    # Day 6 chat(): sends persona + history, then trims to the last few messages
                    reply, st.session_state.history = chat(st.session_state.history, prompt)
        except Exception as error:
            reply = f"Sorry, something went wrong: {error}"
        st.write(reply)
        show_sources(sources)
    st.session_state.messages.append({"role": "assistant", "content": reply, "sources": sources})
