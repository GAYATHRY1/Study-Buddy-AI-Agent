"""Day 4: prompt templates and my first chain.

Run it from the repo folder with:  python day04_challenge.py
It does three things:
  1. Shows what a prompt template looks like once the blanks are filled (no AI call)
  2. Explains the same topic at three levels: beginner, intermediate, advanced
  3. Runs the full chain: explanation -> 5 revision points
Change TOPIC below to anything from my subject.
"""
import time

from studybuddy.chains import LEVELS, STUDY_SUBJECT, explain, explain_prompt, study

TOPIC = "attention in transformers"


def line(title):
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)


# 1. The template with its blanks filled in. Nothing is sent to the model here.
line("1. What the filled-in template looks like")
messages = explain_prompt.format_messages(subject=STUDY_SUBJECT, audience=LEVELS["beginner"], topic=TOPIC)
for message in messages:
    print(f"[{message.type}] {message.content}")

# 2. Same template, same topic, three levels
for level in LEVELS:
    line(f"2. {TOPIC}, {level} level")
    start = time.time()
    print(explain(TOPIC, level))
    print(f"\n({time.time() - start:.1f}s)")

# 3. The full chain: explain, then turn the explanation into revision points
line(f"3. Full chain on '{TOPIC}': explanation -> revision points")
start = time.time()
result = study(TOPIC, "beginner")
print("EXPLANATION:\n" + result["explanation"])
print("\nREVISION POINTS:\n" + result["revision_points"])
print(f"\n(whole chain: {time.time() - start:.1f}s, two calls to the model)")
