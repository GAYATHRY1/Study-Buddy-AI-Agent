"""StudyBuddy's chat (Day 6).

LLMs don't remember anything between calls. Every call starts from zero.
So how does a chat app "remember" what I said earlier? It keeps a list of
every message and sends the WHOLE list to the model on every turn:

    [persona]  [me: hi, I'm ...]  [StudyBuddy: ...]  [me: new question]
       ^ system message              ^ the history       ^ this turn

The catch: the longer the chat, the longer that list. More tokens means
it costs more, replies get slower, and one day the list won't fit in the
context window. So there's a trimming rule: keep the system message
(StudyBuddy's persona) and only the last few messages.

    chat(history, user_text)  ->  (reply_text, updated_history)
"""
from langchain_core.messages import HumanMessage, SystemMessage

from studybuddy.llm import get_llm

# StudyBuddy's persona: its tone, its rules and what it should not do.
# This is always the first message in the history, and trimming never removes it.
PERSONA = """You are StudyBuddy, a friendly study helper for a beginner learning generative AI.

How you talk:
- Warm, patient and encouraging. Short sentences, everyday words, and explain any jargon you use.
- Keep replies short (under 120 words) unless the learner asks for more detail.
- When you explain something, end with ONE short check-your-understanding question.
- When the learner tells you something about themselves (their name, their exam, their goals), use it naturally later.

What you don't do:
- Don't make things up. If you don't know, or you're not sure, say so.
- If you can't see something from earlier in the chat, say you don't have it rather than guessing.
- Don't just hand over answers to a test or assignment; help the learner work it out."""

# Trimming rule: how many of the latest messages to keep (on top of the persona).
# One turn = 2 messages (mine + StudyBuddy's), so 10 messages = the last 5 turns.
# The Day 6 challenge also tries 4 messages = only the last 2 turns.
KEEP_LAST = 10

llm = get_llm(temperature=0.5)


def new_history():
    """Start a fresh chat: just the persona, no messages yet."""
    return [SystemMessage(PERSONA)]


def trim_history(history, keep_last=KEEP_LAST):
    """Keep the system message (persona) plus only the last `keep_last` messages."""
    if keep_last is None or len(history) <= keep_last + 1:
        return list(history)
    return [history[0]] + history[-keep_last:]


def chat(history, user_text, keep_last=KEEP_LAST):
    """Send one message to StudyBuddy.

    history: the list of messages so far (starts with the persona).
    user_text: what I just typed.
    keep_last: how many recent messages to keep after this turn.
               None means keep everything (full memory, no trimming).

    Returns (reply_text, updated_history).
    """
    history = list(history) + [HumanMessage(user_text)]
    reply = llm.invoke(history)  # the model sees the whole list, every single time
    history.append(reply)  # StudyBuddy's reply goes back into the history too
    history = trim_history(history, keep_last)  # same idea as the Notion starter: [history[0]] + history[-N:]
    return reply.content, history
