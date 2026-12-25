"""Day 5: structured output, flashcards and a terminal quiz.

Run it from the repo folder with:  python day05_challenge.py
It does three things:
  1. Makes 5 flashcards about my topic (clean data, not text)
  2. Shows my check catching a broken quiz question (no AI call)
  3. Makes 3 checked quiz questions and runs a quiz here in the terminal,
     keeping score. Type A, B, C or D and press Enter.
Change the topics below to anything from my subject.
"""
from studybuddy.chains import make_flashcards, make_quiz
from studybuddy.schemas import QuizQuestion, check_question

FLASHCARD_TOPIC = "how LLMs are trained"
QUIZ_TOPIC = "tokens and the context window"
LETTERS = "ABCD"


def line(title):
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)


# 1. Flashcards. The result is a FlashcardSet object, so I can loop over
#    result.cards and use card.question and card.answer directly.
line(f"1. Flashcards: {FLASHCARD_TOPIC}")
flashcards = make_flashcards(FLASHCARD_TOPIC)
print(f"(got a {type(flashcards).__name__} with {len(flashcards.cards)} cards)\n")
for number, card in enumerate(flashcards.cards, start=1):
    print(f"Q{number}: {card.question}")
    print(f"A{number}: {card.answer}\n")

# 2. The shape can be right while a value is wrong. Here's a question I
#    broke on purpose (correct_index 4, but only 0 to 3 exist).
line("2. Does my check catch a broken question?")
broken = QuizQuestion(
    question="What does LLM stand for?",
    options=["Large language model", "Long learning machine", "Low latency model", "Linear logic model"],
    correct_index=4,
    explanation="LLM means large language model.",
)
problems = check_question(broken)
print("Problems found:", problems if problems else "none")

# 3. The quiz. make_quiz() checks every question before I get it.
line(f"3. Quiz time: {QUIZ_TOPIC}")
quiz = make_quiz(QUIZ_TOPIC)
score = 0
for number, question in enumerate(quiz.questions, start=1):
    print(f"\nQuestion {number} of {len(quiz.questions)}: {question.question}")
    for letter, option in zip(LETTERS, question.options):
        print(f"  {letter}) {option}")

    answer = ""
    while answer not in LETTERS or not answer:
        answer = input("Your answer (A/B/C/D): ").strip().upper()[:1]

    right_letter = LETTERS[question.correct_index]
    if answer == right_letter:
        score += 1
        print("Correct!")
    else:
        print(f"Not quite. The answer is {right_letter}) {question.options[question.correct_index]}")
    print(f"Why: {question.explanation}")

line(f"Final score: {score} / {len(quiz.questions)}")
print("Did the model get any question or answer wrong? Note it down for daily/day05.md!")
