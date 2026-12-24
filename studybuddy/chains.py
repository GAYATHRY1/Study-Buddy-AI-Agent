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
"""
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough

from studybuddy.llm import get_llm

# The subject I picked on Day 1
STUDY_SUBJECT = "generative AI"

# The three levels the challenge asks for
LEVELS = ["school", "college", "professional"]

# Template 1: explain a topic at a chosen level
explain_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are StudyBuddy, a friendly study helper for {subject}. "
            "Explain topics to a {level} learner in under 120 words.\n"
            "school: everyday words, no jargon, one example from daily life.\n"
            "college: the proper terms, each explained in a few words.\n"
            "professional: precise and technical, mention one trade-off or limitation.",
        ),
        ("human", "Explain {topic}."),
    ]
).partial(subject=STUDY_SUBJECT)  # subject is always the same, so it's filled in once here

# Template 2: turn an explanation into revision points
revision_prompt = ChatPromptTemplate.from_template(
    "Turn this into 3 short revision bullet points, one line each, "
    "using only what is in the text. No intro.\n\n{explanation}"
)

llm = get_llm()

# Step 1 on its own: {"level": ..., "topic": ...} -> explanation text
explain_chain = explain_prompt | llm | StrOutputParser()

# Step 2 on its own: {"explanation": ...} -> 3 revision points
revision_chain = revision_prompt | llm | StrOutputParser()

# The two-step workflow: explain, then turn it into revision points.
# RunnablePassthrough.assign keeps what came in and adds one new item,
# so the result has the topic, the level, the explanation and the points.
study_chain = RunnablePassthrough.assign(explanation=explain_chain) | RunnablePassthrough.assign(
    revision_points=revision_chain
)
