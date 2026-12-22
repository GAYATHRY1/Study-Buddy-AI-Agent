"""StudyBuddy's connection to the AI model.

Every other part of StudyBuddy calls get_llm() instead of setting up
the model itself, so if I ever switch models I only change it here.
"""
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()  # reads GROQ_API_KEY from my .env file (never from the code)

# A model on Groq's free developer plan. The list is at console.groq.com/docs/models
# (llama-3.3-70b-versatile from the starter code now needs an enterprise plan)
DEFAULT_MODEL = "openai/gpt-oss-20b"


def get_llm(temperature=0.3, model=DEFAULT_MODEL, max_tokens=1024):
    """Return the chat model StudyBuddy uses.

    temperature: 0 = steady, same answer each time. Higher = more creative.
    max_tokens: the longest reply allowed.
    """
    extra = {}
    if model.startswith("openai/gpt-oss"):
        # gpt-oss "thinks" before it answers; keep the thinking short
        # so it doesn't use up the whole reply budget
        extra["reasoning_effort"] = "low"
    return ChatGroq(model=model, temperature=temperature, max_tokens=max_tokens, **extra)
