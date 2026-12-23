r"""Day 3 extra: one more model, the same three questions.

Run it from the repo folder with:  ..\.venv\Scripts\python.exe day03_extra.py
Compare its table with the gpt-oss results in daily/day03.md.
"""
import time

from studybuddy.llm import get_llm

PROMPTS = [
    "What is generative AI? Answer in one line.",
    "Explain what a token is in an LLM, in 2 short lines, for a beginner.",
    "Give me 3 quick quiz questions about transformers, with answers.",
]

NAME = "Groq Qwen (qwen3.8-27b)"
# Qwen "thinks" before it answers; reasoning_format="hidden" keeps the
# thinking out of the reply so I only see the answer
llm = get_llm(provider="groq", model="qwen/qwen3.8-27b", max_tokens=2048, reasoning_format="hidden")

print("=" * 60)
print(NAME)
print("=" * 60)
times = []
for i, prompt in enumerate(PROMPTS, start=1):
    start = time.time()
    try:
        answer = llm.invoke(prompt).content
    except Exception as error:
        print(f"\nCouldn't get an answer: {error}")
        break
    seconds = time.time() - start
    times.append(seconds)
    print(f"\n--- Prompt {i} ({seconds:.1f}s) ---")
    print(answer)

if len(times) == len(PROMPTS):
    print("\n" + "=" * 60)
    print("ROW FOR THE TABLE IN daily/day03.md")
    print("=" * 60)
    cells = " | ".join(f"{t:.1f}s" for t in times)
    print(f"| {NAME} | {cells} | {sum(times) / len(times):.1f}s | ? |")
