"""StudyBuddy's data shapes (Day 5).

Free text is easy for me to read but hard for code to use. If I want a
quiz, my code needs to know exactly where the question is, where the four
options are and which one is right. So instead of asking the model for
text, I describe the shape I want with Pydantic models, and
with_structured_output() makes the model fill in that shape.

The description on each field is sent to the model too, so it works like
a little instruction for that one field.
"""
from pydantic import BaseModel, Field


class Flashcard(BaseModel):
    question: str = Field(description="A short question")
    answer: str = Field(description="A one-line answer")


class FlashcardSet(BaseModel):
    topic: str = Field(description="The topic these flashcards are about")
    cards: list[Flashcard] = Field(description="The flashcards")


class QuizQuestion(BaseModel):
    question: str = Field(description="A multiple-choice question")
    options: list[str] = Field(description="Exactly four answer options, without A/B/C/D letters in front")
    correct_index: int = Field(description="Position of the correct option in the list: 0, 1, 2 or 3")
    explanation: str = Field(description="One line on why the correct option is right")


class Quiz(BaseModel):
    topic: str = Field(description="The topic of the quiz")
    questions: list[QuizQuestion] = Field(description="The quiz questions")


def check_question(q: QuizQuestion) -> list[str]:
    """Return what's wrong with a quiz question (an empty list means it's fine).

    The model always gives me the right shape, but a field can still hold
    a wrong value, like correct_index = 4 when there are only 4 options
    (0 to 3). My code checks the things that would break the quiz.
    """
    problems = []
    if len(q.options) != 4:
        problems.append(f"has {len(q.options)} options instead of 4")
    if not 0 <= q.correct_index <= 3:
        problems.append(f"correct_index is {q.correct_index}, but it must be between 0 and 3")
    if len({option.strip().lower() for option in q.options}) != len(q.options):
        problems.append("two options are the same")
    if not q.question.strip():
        problems.append("the question is empty")
    return problems
