"""Day 6: a chatbot that remembers.

Run it from the repo folder in one of two ways:
    python day06_challenge.py          -> full memory (nothing trimmed)
    python day06_challenge.py trim     -> trimmed: persona + only the last 4 messages

Type quit (or exit) to stop.

The test (do it once in each mode and compare):
  1. Tell StudyBuddy your name and your exam date.
  2. Chat about something else for 3 or 4 turns (ask it to explain a few things).
  3. Ask: "What's my name and when is my exam?"
In trimmed mode, watch the "messages sent" number. Once your first message
falls out of the last 4, StudyBuddy can't see it any more, so it forgets.
"""
import sys

from studybuddy.chat import chat, new_history

TRIMMED = len(sys.argv) > 1 and sys.argv[1].lower() in {"trim", "trimmed", "4"}
KEEP_LAST = 4 if TRIMMED else None  # None = keep everything

mode = "TRIMMED: persona + last 4 messages" if TRIMMED else "FULL MEMORY: nothing trimmed"
print("=" * 60)
print(f"StudyBuddy chat ({mode})")
print("=" * 60)
print("Try this: 1) tell me your name and exam date, 2) chat about")
print("something else for a few turns, 3) ask what I remember.")
print("Type quit to stop.\n")

history = new_history()
turn = 0
while True:
    text = input("You: ").strip()
    if not text:
        continue
    if text.lower() in {"quit", "exit"}:
        break

    turn += 1
    sent = len(history)  # what goes to the model: the history so far + my new message
    reply, history = chat(history, text, keep_last=KEEP_LAST)
    print(f"\nStudyBuddy: {reply}")
    print(f"   (turn {turn} | messages sent this turn: {sent + 1} incl. persona | kept for next turn: {len(history)})\n")

print("\nBye! Note down what StudyBuddy remembered (and when it forgot) for daily/day06.md.")
