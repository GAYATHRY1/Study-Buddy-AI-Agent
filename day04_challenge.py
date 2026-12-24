"""Day 4: prompt templates and my first chain.

Run it from the repo folder with:  python day04_challenge.py
It does three things:
  1. Shows what a prompt template looks like once the blanks are filled (no AI call)
  2. explain_chain: one topic at three levels (school, college, professional)
  3. study_chain: explanation -> 3 revision points, on three topics at once with .batch()
Change the topics below to anything from my subject.
"""
import time

from studybuddy.chains import LEVEL_STYLES, LEVELS, explain_chain, explain_prompt, study_chain

LEVEL_TOPIC = "attention in transformers"
BATCH_TOPICS = ["tokens", "temperature", "context window"]


def line(title):
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)


# 1. The template with its blanks filled in. Nothing is sent to the model here.
line("1. What the filled-in template looks like")
for message in explain_prompt.format_messages(level="school", style=LEVEL_STYLES["school"], topic=LEVEL_TOPIC):
    print(f"[{message.type}] {message.content}")

# 2. Same chain, same topic, three levels. .batch() sends all three at once.
start = time.time()
answers = explain_chain.batch([{"level": level, "topic": LEVEL_TOPIC} for level in LEVELS])
seconds = time.time() - start
for level, answer in zip(LEVELS, answers):
    line(f"2. explain_chain: {LEVEL_TOPIC}, {level} level")
    print(answer)
print(f"\n(all three levels together: {seconds:.1f}s)")

# 3. The two-step workflow on three topics at once
start = time.time()
results = study_chain.batch([{"level": "college", "topic": topic} for topic in BATCH_TOPICS])
seconds = time.time() - start
for result in results:
    line(f"3. study_chain: {result['topic']} (college level)")
    print("EXPLANATION:\n" + result["explanation"])
    print("\nREVISION POINTS:\n" + result["revision_points"])
print(f"\n(three topics, two steps each, with .batch(): {seconds:.1f}s)")
