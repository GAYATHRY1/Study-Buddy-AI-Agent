"""Day 3 challenge: the same three questions on different models.

Run it from the repo folder with:  python day03_challenge.py
It times every answer and prints a table at the end for daily/day03.md.
If Ollama isn't installed or running, it just skips the local model.
"""
import time

from studybuddy.llm import get_llm

PROMPTS = [
    "What is generative AI? Answer in one line.",
    "Explain what a token is in an LLM, in 2 short lines, for a beginner.",
    "Give me 3 quick quiz questions about transformers, with answers.",
]

MODELS = {
    "Groq large (gpt-oss-120b)": ("groq", "openai/gpt-oss-120b"),
    "Groq small (gpt-oss-20b)": ("groq", "openai/gpt-oss-20b"),
    "Local Ollama (llama3.2)": ("ollama", "llama3.2"),
}

results = {}  # model name -> list of seconds per prompt

for name, (provider, model_id) in MODELS.items():
    print("=" * 60)
    print(name)
    print("=" * 60)
    try:
        llm = get_llm(provider=provider, model=model_id)
    except ImportError:
        print("Skipped: langchain-ollama isn't installed (that's fine).\n")
        continue

    times = []
    for i, prompt in enumerate(PROMPTS, start=1):
        start = time.time()
        try:
            answer = llm.invoke(prompt).content
        except Exception as error:  # e.g. Ollama app not running
            print(f"Skipped: couldn't reach this model ({type(error).__name__}).\n")
            break
        seconds = time.time() - start
        times.append(seconds)
        print(f"\n--- Prompt {i} ({seconds:.1f}s) ---")
        print(answer)
    if len(times) == len(PROMPTS):
        results[name] = times
    print()

# The table to paste into daily/day03.md (add your 1-5 quality scores)
print("=" * 60)
print("TABLE FOR daily/day03.md")
print("=" * 60)
print("| Model | Prompt 1 | Prompt 2 | Prompt 3 | Average | Quality (1-5) |")
print("|---|---|---|---|---|---|")
for name, times in results.items():
    cells = " | ".join(f"{t:.1f}s" for t in times)
    print(f"| {name} | {cells} | {sum(times) / len(times):.1f}s | ? |")
