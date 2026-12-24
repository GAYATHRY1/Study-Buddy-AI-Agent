"""StudyBuddy's chains (Day 4).

A prompt template is a prompt with blanks, like a form: {topic} and
{audience} get filled in each time, so I write the prompt once and reuse it.

A chain joins steps with | so the output of one step goes straight
into the next one:

    prompt template   |   model     |   output parser
    (fill the blanks)    (answers)      (keeps just the text)

StudyBuddy now has two chains:
    explain chain:   topic + level  ->  an explanation at my level
    revision chain:  explanation    ->  5 short revision points
and study_chain joins them, so one call gives me both.
"""
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough

from studybuddy.llm import get_llm

# The subject I picked on Day 1
STUDY_SUBJECT = "generative AI"

# What each level means, in words the model understands
LEVELS = {
    "beginner": "a complete beginner. Use everyday words, no jargon, and one simple example from daily life",
    "intermediate": "someone who knows the basics. Use the proper terms, but explain each one in a few words",
    "advanced": "someone preparing for a job interview. Be precise and technical, and mention one trade-off or limitation",
}

# Template 1: explain a topic at a chosen level
explain_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are StudyBuddy, a friendly study helper for {subject}. "
            "Explain things for {audience}. Keep it under 150 words.",
        ),
        ("human", "Explain this topic: {topic}"),
    ]
)

# Template 2: turn an explanation into revision points
revision_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You turn study notes into revision points. Give exactly 5 bullet points, "
            "one line each, using only what is in the notes. No intro, no outro.",
        ),
        ("human", "Notes:\n{explanation}"),
    ]
)


def make_explain_chain(llm=None):
    """topic + audience -> explanation (as plain text)."""
    return explain_prompt | (llm or get_llm()) | StrOutputParser()


def make_revision_chain(llm=None):
    """explanation -> 5 revision points (as plain text)."""
    return revision_prompt | (llm or get_llm(temperature=0)) | StrOutputParser()


def make_study_chain(llm=None):
    """topic + audience -> explanation AND revision points.

    RunnablePassthrough.assign keeps everything that came in and adds one
    new item, so the result is a dictionary with the topic, the
    explanation and the revision points all together.
    """
    llm = llm or get_llm()
    return RunnablePassthrough.assign(explanation=make_explain_chain(llm)) | RunnablePassthrough.assign(
        revision_points=make_revision_chain(llm)
    )


def _inputs(topic, level):
    if level not in LEVELS:
        raise ValueError(f"level must be one of {list(LEVELS)}, not '{level}'")
    return {"subject": STUDY_SUBJECT, "audience": LEVELS[level], "topic": topic}


def explain(topic, level="beginner", llm=None):
    """Easy way to use the explain chain: explain("tokens", "beginner")."""
    return make_explain_chain(llm).invoke(_inputs(topic, level))


def study(topic, level="beginner", llm=None):
    """Explanation plus revision points in one go. Returns a dictionary."""
    return make_study_chain(llm).invoke(_inputs(topic, level))
