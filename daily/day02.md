# Day 2: Setting up and my first LLM call

**What I set up today:** Python 3.13, Antigravity as my editor, a virtual environment (a clean box of packages just for this project) and a free Groq API key. The key lives in a `.env` file on my laptop and is in `.gitignore`, so it never goes to GitHub.

**What LangChain is, in my words:** One simple way to talk to lots of different AI models. If I switch models later, I only change one line in `studybuddy/llm.py`.

**An API call is just a web request:** My code sends my message to Groq's servers, the model writes a reply and sends it back. The API key is like a password that says it's me.

**The three kinds of messages:**
- System message: the model's role and rules ("you are a patient teacher")
- Human message: my question
- AI message: the reply

**A hiccup on the way:** The starter code's model (llama-3.3-70b-versatile) gave me a 404 "model not found" error. My key was fine; that model now needs a paid plan on Groq. I switched to openai/gpt-oss-20b, which is on the free plan, by changing one line in `studybuddy/llm.py`. That's exactly why `get_llm()` lives in one place.

**My first LLM reply:**
Question: "What is a transformer in AI? Explain in 3 short lines."
Reply (patient teacher): "A transformer is a neural-network model that reads all parts of a sequence at once, not one step at a time. It uses 'attention' to weigh which words (or tokens) matter most for each prediction. Because of this, it learns language patterns very quickly and powers tools like ChatGPT."

**Same question, three personalities:**
- Patient teacher: simple words, no jargon, ended with ChatGPT as an example
- Strict examiner: short and technical (self-attention, recurrence, long-range dependencies, GPT and BERT)
- Cricket friend: a transformer is like a captain who watches the whole field, spots the batsman's weakness and decides the best play for every ball

Funniest one: "A transformer is like a cricket captain who watches the whole field, not just one bowler, and decides the best play for every ball." Honestly this one made attention click for me better than the textbook version.

**Temperature 0 vs 1:**
At temperature 0: both runs came out word for word the same.
At temperature 1: the two runs were worded differently, and one even switched from bullet points to a numbered list.
What I learned: temperature 0 is for when I want the same steady answer every time (like revision notes), higher is for when I want variety.

**What I added to StudyBuddy:** `studybuddy/llm.py` with a `get_llm()` function, `day02_challenge.py`, plus `requirements.txt`, `.env.example` (key name only, no value) and `.gitignore`.
