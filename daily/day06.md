# Day 6: A chatbot that remembers

**The surprise:** LLMs don't remember anything. Every call starts from zero. A chat app only *looks* like it remembers because it sends the whole conversation to the model again on every turn.

**What I built:** `studybuddy/chat.py` with a `chat(history, user_text)` function. It adds my message to the history, sends the whole list to the model, adds StudyBuddy's reply to the list, and gives me back the reply and the updated history. There's also a trimming rule: keep the system message plus only the last few messages. `day06_challenge.py` is a chat loop in the terminal, with a counter showing how many messages get sent each turn.

**StudyBuddy's persona** lives in the system message, which is always first in the history and never trimmed: friendly and encouraging, short replies, explains any jargon, ends every explanation with one check-your-understanding question, and says "I don't know" instead of guessing.

## The test

Same test in both runs: tell it my name and exam date (Gayathry, 15/7/2027), chat about other things, then ask "What's my name and when is my exam?"

**Before trimming (full memory):** it remembered. It even used my name on its own in turn 3 ("Sure thing, Gayathry!") while making flashcards, and when I asked the memory question it still had my name and exam date. The catch: the counter went 2, 4, 6, 8... messages sent per turn. Every turn sends more tokens than the last one, so a long chat gets slower, costs more and would one day hit the context window.

**After trimming (system message + last 4 messages):**

| Turn | What I said | Messages sent | Does it still have my name? |
|---|---|---|---|
| 1 | Gayathry 15/7/2027 | 2 | yes |
| 2 | studying for the exam | 4 | yes |
| 3 | explain tokens | 6 | yes, my first message is just about to drop off |
| 4 | explain temperature | 6 | no, it's gone |
| 5 | explain embeddings | 6 | no |
| 6 | What's my name and when is my exam? | 6 | "I'm sorry, I don't have that information. Could you remind me of your name and exam date?" |

**When it started to forget:** from turn 4. Four messages is only the last two back-and-forths, so after two other questions my first message fell out of the list and StudyBuddy had no way to know it. The good part: it said it didn't know instead of making up a name, so the "don't guess" rule in the persona worked. And the counter stayed at 6 messages no matter how long the chat got.

**Other things I noticed:**
- The check-your-understanding question showed up at the end of every explanation, so the persona really is steering it.
- It didn't stick to "under 120 words" though. Some replies had big tables and even a formula for temperature. The persona is a strong nudge, not a hard rule.

**What I learned:** memory in a chat app is just a list I keep and resend. Full history = it remembers everything but gets heavier every turn. Trimmed history = fast and cheap, but it forgets anything older than the window. My default in `chat.py` keeps the last 10 messages (5 turns) as a middle ground. Next idea: keep the important facts (name, exam date) in the system message or summarise the old part, so they survive trimming.
