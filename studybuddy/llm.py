"""StudyBuddy's connection to the AI model.

Every other part of StudyBuddy calls get_llm() instead of setting up
the model itself. Which model it gets is decided by LLM_PROVIDER in my
.env file:
    LLM_PROVIDER=groq    -> a model in Groq's cloud (needs GROQ_API_KEY)
    LLM_PROVIDER=ollama  -> a model running on my own laptop with Ollama
The rest of StudyBuddy never needs to know which one it is using.
"""
import os

from dotenv import load_dotenv

load_dotenv()  # reads GROQ_API_KEY and LLM_PROVIDER from my .env file (never from the code)

# Default model for each provider.
# Groq list: console.groq.com/docs/models (the Llama models there now need an enterprise plan)
GROQ_MODEL = "openai/gpt-oss-120b"  # picked on Day 3: as fast as the small one, and it got the topic right
# Ollama: a small model I download once with "ollama pull llama3.2"
OLLAMA_MODEL = "llama3.2"


def get_llm(temperature=0.3, model=None, max_tokens=1024, provider=None, **extra_settings):
    """Return the chat model StudyBuddy uses.

    temperature: 0 = steady, same answer each time. Higher = more creative.
    max_tokens: the longest reply allowed.
    provider: leave empty to use LLM_PROVIDER from .env (groq if it isn't set).
    model: leave empty to use that provider's default model.
    extra_settings: anything else the model accepts (for example reasoning_format).
    """
    provider = (provider or os.getenv("LLM_PROVIDER") or "groq").strip().lower()

    if provider == "groq":
        from langchain_groq import ChatGroq

        model = model or GROQ_MODEL
        extra = dict(extra_settings)
        if model.startswith("openai/gpt-oss"):
            # gpt-oss "thinks" before it answers; keep the thinking short
            # so it doesn't use up the whole reply budget
            extra.setdefault("reasoning_effort", "low")
        return ChatGroq(model=model, temperature=temperature, max_tokens=max_tokens, **extra)

    if provider == "ollama":
        # only needed if I use Ollama: pip install langchain-ollama
        from langchain_ollama import ChatOllama

        return ChatOllama(model=model or OLLAMA_MODEL, temperature=temperature, num_predict=max_tokens, **extra_settings)

    raise ValueError(f"LLM_PROVIDER must be 'groq' or 'ollama', not '{provider}'")
