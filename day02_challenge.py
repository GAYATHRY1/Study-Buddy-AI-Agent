"""Day 2 challenge: one question, three personalities, two temperatures.

Run it from the repo folder with:  python day02_challenge.py
"""
from studybuddy.llm import get_llm

QUESTION = "What is a transformer in AI? Explain in 3 short lines."

PERSONALITIES = {
    "Patient teacher": "You are a patient teacher for absolute beginners.",
    "Strict examiner": "You are a strict examiner. Be short, precise and a little tough.",
    "Cricket friend": "You are my friend who explains everything with cricket examples.",
}

# Part 1: same question, three system messages
print("=" * 60)
print("PART 1: same question, three personalities")
print("=" * 60)
llm = get_llm(temperature=0.3)
for name, system_message in PERSONALITIES.items():
    reply = llm.invoke([("system", system_message), ("human", QUESTION)])
    print(f"\n--- {name} ---")
    print(reply.content)

# Part 2: the patient teacher at temperature 0 and 1, twice each
print("\n" + "=" * 60)
print("PART 2: patient teacher at temperature 0 and 1 (two runs each)")
print("=" * 60)
for temp in (0, 1):
    llm = get_llm(temperature=temp)
    for run in (1, 2):
        reply = llm.invoke([("system", PERSONALITIES["Patient teacher"]), ("human", QUESTION)])
        print(f"\n--- temperature {temp}, run {run} ---")
        print(reply.content)
