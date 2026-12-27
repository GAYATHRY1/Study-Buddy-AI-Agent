# Day 7: Mini project, StudyBuddy web app with Streamlit

**The big step:** StudyBuddy isn't stuck in the terminal anymore. It's a real web page that opens in my browser. This is StudyBuddy v0.1, my first project to show.

**What I learned:**
- **Streamlit** turns a plain Python file into a web app. No HTML at all.
- Every time I click or type, Streamlit runs the **whole file again from the top**. That sounds wasteful, but it's why the code is so simple.
- Because the file reruns, normal variables get wiped every click. Anything that has to survive (like the chat) goes in **`st.session_state`**, which Streamlit keeps for me.
- **`st.chat_input`** gives the message box at the bottom, and **`st.chat_message`** draws the chat bubbles.
- My Groq key still stays in `.env`. `app.py` never sees it, `studybuddy/llm.py` reads it.

**What I built:** `app.py`, which puts Days 4 to 6 together in one page:

| Part | Where | Uses |
|---|---|---|
| Chat | main page | Day 6 `chat()` with the StudyBuddy persona and trimmed history |
| Explain | sidebar: topic + level + button | Day 4 `study_chain` (explanation + 3 revision points) |
| Flashcards | sidebar: same topic box + button | Day 5 `make_flashcards`, each card in a click-to-open box |

There's also a "Start a new chat" button, and errors (like the free tier's 429 rate limit) show up as a message instead of crashing the page.

**One small design thing:** the Day 6 chat trims the history to the last few messages before sending it to the model. If I showed that same list on screen, old messages would vanish from the page! So the app keeps two lists: `history` (trimmed, what the model gets) and `messages` (everything, what I see).

## My test run

I ran it on my laptop with `streamlit run app.py`:
- **Chat:** asked "What is generative AI, in simple words?" and got a simple explanation that ended with a check question, so the persona still works in the web app.
- **Explain:** "tokens" at college level gave a clear breakdown: sub-word pieces, the vocabulary, encoding and decoding, and the context window.
- **Flashcards:** "tokens" gave click-to-reveal cards like "What is a token in language models?" → "A basic unit of text, like a word or subword piece."

**What broke:** honestly, nothing today! After the folder path mix-up on Day 6, I made sure to run it from inside the project folder.

![StudyBuddy v0.1 flashcards](../images/studybuddy-v0.1-flashcards.jpg)

**Next:** Day 8, StudyBuddy starts reading my own documents (the 3 PDFs in `data/`).
