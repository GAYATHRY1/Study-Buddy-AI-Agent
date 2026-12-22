"""StudyBuddy's connection to the AI model.

Every other part of StudyBuddy calls get_llm() instead of setting up
the model itself, so if I ever switch models I only change it here.
"""
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()  # reads GROQ_API_KEY from my .env file (never from the code)

# A current Groq model. The list is at console.groq.com/docs/models
DEFAULT_MODEL = "llama-3.3-70b-versatile"


def get_llm(temperature=0.3, model=DEFAULT_MODEL, max_tokens=500):
    """Return the chat model StudyBuddy uses.

    temperature: 0 = steady, same answer each time. Higher = more creative.
    max_tokens: the longest reply allowed.
    """
    return ChatGroq(model=model, temperature=temperature, max_tokens=max_tokens)
