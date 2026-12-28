"""StudyBuddy's chains (Day 4).

A prompt template is a prompt with blanks, like a form: {topic} and
{level} get filled in each time, so I write the prompt once and reuse it.
All the prompt text lives in the templates below, not in the code that
calls them.

A chain joins steps with | so the output of one step goes straight
into the next one (this pipe syntax is called LCEL):

    prompt template   |   model     |   output parser
    (fill the blanks)    (answers)      (keeps just the text)

StudyBuddy now has two chains:
    explain_chain:  topic + level  ->  an explanation at that level
    study_chain:    topic + level  ->  explanation, then 3 revision points

study_chain is a workflow: I decide the steps and their order. In an
agent (later in the challenge) the model decides the steps itself.

Day 5 added two helpers that return clean data instead of text
(the shapes are in schemas.py):
    make_flashcards(topic)  ->  a FlashcardSet (topic + list of cards)
    make_quiz(topic)        ->  a Quiz (questions with 4 options each),
                                checked in code before I use it

Day 8 added summaries of my own documents (loaded with loaders.py):
    summarise_chain:          any text  ->  5 beginner bullet points
    stuff_summary(docs)       all the text in ONE prompt (short text)
    map_reduce_summary(docs)  summarise each part, then summarise the
                              summaries (long text)
"""
import random
import time

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough

from studybuddy.llm import get_llm
from studybuddy.schemas import FlashcardSet, Quiz, check_question

# The subject I picked on Day 1
STUDY_SUBJECT = "generative AI"

# The three levels the challenge asks for, and how each one should sound.
# Only the chosen level's style goes into the prompt. (When I put all three
# in at once, the model sometimes wrote all three levels in one answer!)
LEVEL_STYLES = {
    "school": "Use everyday words, no jargon, and one example from daily life.",
    "college": "Use the proper terms and explain each one in a few words.",
    "professional": "Be precise and technical, and mention one trade-off or limitation.",
}
LEVELS = list(LEVEL_STYLES)

# Template 1: explain a topic at a chosen level
explain_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are StudyBuddy, a friendly study helper for {subject}. "
            "Explain topics to a {level} learner in under 120 words. {style} "
            "Write for this one level only.",
        ),
        # "in the context of generative AI" stops mix-ups like temperature (the weather) vs temperature (the LLM setting)
        ("human", "Explain {topic}, in the context of {subject}."),
    ]
).partial(subject=STUDY_SUBJECT)  # subject is always the same, so it's filled in once here

# Template 2: turn an explanation into revision points
revision_prompt = ChatPromptTemplate.from_template(
    "Turn this into 3 short revision bullet points, one line each, "
    "using only what is in the text. No intro.\n\n{explanation}"
)

llm = get_llm()

# Step 1 on its own: {"level": ..., "topic": ...} -> explanation text.
# The first step looks up the style for the chosen level and adds it as {style}.
explain_chain = (
    RunnablePassthrough.assign(style=lambda inputs: LEVEL_STYLES[inputs["level"]])
    | explain_prompt
    | llm
    | StrOutputParser()
)

# Step 2 on its own: {"explanation": ...} -> 3 revision points
revision_chain = revision_prompt | llm | StrOutputParser()

# The two-step workflow: explain, then turn it into revision points.
# RunnablePassthrough.assign keeps what came in and adds one new item,
# so the result has the topic, the level, the explanation and the points.
study_chain = RunnablePassthrough.assign(explanation=explain_chain) | RunnablePassthrough.assign(
    revision_points=revision_chain
)


# ---------------------------------------------------------------------------
# Day 5: structured output (flashcards and quizzes)
# ---------------------------------------------------------------------------
# with_structured_output() means the model hands back a filled-in Pydantic
# object (from schemas.py) instead of text, so my code can use the fields
# directly: card.question, question.options[2] and so on.

flashcard_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are StudyBuddy, a friendly study helper for {subject}. "
            "Make exactly {count} flashcards for a {level} learner. {style} "
            "Keep each question short and each answer to one line. "
            "Only use facts you are sure of.",
        ),
        ("human", "Make {count} flashcards about {topic}, in the context of {subject}."),
    ]
).partial(subject=STUDY_SUBJECT)

quiz_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are StudyBuddy, a friendly study helper for {subject}. "
            "Write exactly {count} multiple-choice questions for a {level} learner. {style} "
            "Each question has exactly four options: one clearly correct, three that sound "
            "believable but are wrong. correct_index is the position of the correct option "
            "in the list (0, 1, 2 or 3). Only use facts you are sure of.",
        ),
        ("human", "Write a {count}-question quiz about {topic}, in the context of {subject}."),
    ]
).partial(subject=STUDY_SUBJECT)

# Same prompt | model pipe as Day 4, but the model now returns an object.
# (No StrOutputParser at the end, because there's no text to clean up.)
flashcard_chain = (
    RunnablePassthrough.assign(style=lambda inputs: LEVEL_STYLES[inputs["level"]])
    | flashcard_prompt
    | llm.with_structured_output(FlashcardSet)
)
quiz_chain = (
    RunnablePassthrough.assign(style=lambda inputs: LEVEL_STYLES[inputs["level"]])
    | quiz_prompt
    | llm.with_structured_output(Quiz)
)


def make_flashcards(topic, count=5, level="college"):
    """Return a FlashcardSet with `count` flashcards about the topic."""
    result = flashcard_chain.invoke({"topic": topic, "count": count, "level": level})
    result.cards = result.cards[:count]  # sometimes the model makes one extra
    return result


def make_quiz(topic, count=3, level="college", tries=3):
    """Return a Quiz with `count` checked questions about the topic.

    Every question goes through check_question() first. A broken one (say
    correct_index = 4) is thrown away, and I ask the model again for the
    ones still missing, up to `tries` times.
    """
    good = []
    for _ in range(tries):
        missing = count - len(good)
        if missing <= 0:
            break
        quiz = quiz_chain.invoke({"topic": topic, "count": missing, "level": level})
        for question in quiz.questions:
            problems = check_question(question)
            if problems:
                print(f"  (threw away a broken question: {'; '.join(problems)})")
            elif len(good) < count:
                good.append(question)

    # Models love putting the right answer in the same spot (often the first
    # one), so I shuffle the options and move correct_index along with them.
    for question in good:
        right_answer = question.options[question.correct_index]
        random.shuffle(question.options)
        question.correct_index = question.options.index(right_answer)

    return Quiz(topic=topic, questions=good)


# ---------------------------------------------------------------------------
# Day 8: summarising my own documents
# ---------------------------------------------------------------------------
# Why not just paste a whole PDF into one prompt? Every model has a context
# window (how much it can read at once), every token costs time and money,
# and my free Groq plan only allows so many tokens per minute. So there are
# two ways to summarise:
#
#   STUFF:       put all the text into one prompt  ->  one summary
#                quick and simple, fine for short text
#
#   MAP-REDUCE:  part 1 -> summary 1  \
#                part 2 -> summary 2   >  summary of the summaries
#                part 3 -> summary 3  /
#                ("map" = do the same job on every part, "reduce" = combine)
#                more calls and slower, but it works for long text

summarise_prompt = ChatPromptTemplate.from_template(
    "You are StudyBuddy. Summarise this for a beginner in 5 short bullet points. "
    "Only use what is in the text.\n\n{text}"
)
combine_prompt = ChatPromptTemplate.from_template(
    "You are StudyBuddy. These are summaries of the parts of one document, in order. "
    "Combine them into one summary for a beginner in 5 short bullet points. "
    "Only use what is in the summaries, and don't repeat a point.\n\n{text}"
)

# A few extra tries, because summaries send a lot of text and the free tier
# sometimes says "429, too many tokens, wait a bit". with_retry() waits a
# little and tries again (up to 4 times) instead of giving up straight away.
summary_llm = llm.with_retry(stop_after_attempt=4)

summarise_chain = summarise_prompt | summary_llm | StrOutputParser()
combine_chain = combine_prompt | summary_llm | StrOutputParser()

# How much text goes into one prompt. 8,000 characters is about 2,000 tokens,
# small enough to stay friendly with the free tier.
STUFF_CHAR_LIMIT = 8000
PART_CHAR_LIMIT = 6000
# Wikipedia PDFs end with pages and pages of references, and the free tier has
# a daily token limit, so by default I only summarise the first few pages.
DEFAULT_MAX_PAGES = 6


def stuff_summary(docs, char_limit=STUFF_CHAR_LIMIT):
    """STUFF: put the text into one prompt and get one summary (1 model call).

    Anything after char_limit characters is cut off, which is why stuff
    only works for short text.
    """
    text = "\n\n".join(d.page_content for d in docs)
    return summarise_chain.invoke({"text": text[:char_limit]})


def make_parts(docs, max_pages=DEFAULT_MAX_PAGES, part_char_limit=PART_CHAR_LIMIT):
    """Group pages into parts of up to part_char_limit characters.

    One part per page would mean one model call per page. Joining short
    pages together means fewer calls, which the free tier likes better.
    """
    docs = docs[:max_pages] if max_pages else docs
    parts, current = [], ""
    for doc in docs:
        page = doc.page_content.strip()
        if not page:
            continue
        if current and len(current) + len(page) > part_char_limit:
            parts.append(current)
            current = ""
        current = f"{current}\n\n{page}" if current else page
    if current:
        parts.append(current)
    # a single very long page still has to fit in one prompt
    return [part[: part_char_limit * 2] for part in parts]


def map_reduce_summary(docs, max_pages=DEFAULT_MAX_PAGES, part_char_limit=PART_CHAR_LIMIT):
    """MAP-REDUCE: summarise each part, then summarise the summaries.

    Returns (final_summary, part_summaries) so I can see the in-between step.
    """
    parts = make_parts(docs, max_pages, part_char_limit)
    if len(parts) == 1:  # nothing to combine, so it's just a stuff summary
        summary = summarise_chain.invoke({"text": parts[0]})
        return summary, [summary]
    # map: the same prompt on every part. .batch() sends them together;
    # max_concurrency=2 means only 2 at a time, to stay inside the free limits
    part_summaries = summarise_chain.batch([{"text": p} for p in parts], config={"max_concurrency": 2})
    # reduce: one summary of all the summaries
    numbered = "\n\n".join(f"Part {i}:\n{s}" for i, s in enumerate(part_summaries, start=1))
    return combine_chain.invoke({"text": numbered}), part_summaries


def summarise_docs(docs, max_pages=DEFAULT_MAX_PAGES):
    """Pick the method by length: stuff for short text, map-reduce for long text.

    Returns (summary, method, seconds).
    """
    start = time.time()
    docs = docs[:max_pages] if max_pages else docs
    total = sum(len(d.page_content) for d in docs)
    if total <= STUFF_CHAR_LIMIT:
        summary, method = stuff_summary(docs), "stuff"
    else:
        summary, _ = map_reduce_summary(docs, max_pages=None)
        method = "map-reduce"
    return summary, method, time.time() - start
