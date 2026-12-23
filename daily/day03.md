# Day 3: Open vs closed models, and comparing models

**Open vs closed models, in my words:**
- Open-weight models (Llama, Gemma, Mistral, gpt-oss): anyone can download the model itself and run it on their own computer or server.
- Closed models (GPT, Gemini, Claude): you can only use them through the company's app or API. You can't download them.

**Cloud vs my own laptop:**
- Groq runs models in the cloud. It's super fast and free to start, but my questions go to their servers.
- Ollama runs a small model on my own laptop. Nothing leaves my computer and there's no key, but it's slower and needs a decent laptop and a big download.

**How to compare models:** answer quality, speed, cost, context window (how much text it can read at once) and free limits.

**The LangChain family:** `langchain-core` (the basic building blocks), `langchain` (the main toolkit), small add-on packages for each model company like `langchain-groq` and `langchain-ollama`, LangGraph (for building agents) and LangSmith (for watching and testing what your app does).

**What I built today:** `get_llm()` in `studybuddy/llm.py` now reads `LLM_PROVIDER` from my `.env` file. Set it to `groq` and StudyBuddy uses Groq's cloud, set it to `ollama` and it uses a model on my laptop. The rest of StudyBuddy doesn't care which one it is. That's the whole point of LangChain: swap the model by changing one line.

**My comparison:** I skipped Ollama today (big download, tired brain, and the challenge says comparing two cloud models is fine) and compared a big and a small model on Groq with `day03_challenge.py`.

The 3 prompts:
1. What is generative AI? Answer in one line.
2. Explain what a token is in an LLM, in 2 short lines, for a beginner.
3. Give me 3 quick quiz questions about transformers, with answers.

| Model | Prompt 1 | Prompt 2 | Prompt 3 | Average | Quality (1-5) |
|---|---|---|---|---|---|
| Groq large (gpt-oss-120b) | 0.6s | 0.5s | 0.5s | 0.6s | 5, 5, 4 (avg 4.7) |
| Groq small (gpt-oss-20b) | 0.4s | 0.3s | 0.6s | 0.4s | 5, 4, 1 (avg 3.3) |
| Groq Qwen (qwen3.8-27b), extra run | 0.6s | 0.2s | 1.3s | 0.7s | 5, 5, 1 (avg 3.7) |

**The numbers we look up instead of test** (from Groq's models page, Dec 2026):
- Context window: 131,072 tokens for both models, roughly a 250-page book at once. Same for both, so it doesn't help me choose.
- Limits: Groq's page only lists the paid plan's limits (the same for both). My own free limits are on the Limits page of my Groq account.
- Cost: free for me. On the paid plan the big model costs about twice as much as the small one ($0.33 vs $0.17 per million input tokens).

Speed and quality we can only find out by trying. Context window, limits and cost are fixed numbers the company publishes, so we just read them.

**The funny part:** I asked both for quiz questions about transformers. The big model gave me questions about self-attention and positional encoding. The small model gave me questions about... electrical power transformers, voltage and silicon steel cores! Totally correct, just the wrong kind of transformer. The big model's questions were a bit advanced for a beginner, which is why it got a 4.

**Extra run with Qwen:** after the form I tried one more model, Qwen (qwen3.8-27b, from Alibaba), with `day03_extra.py`. It gave the friendliest token explanation ("like how you read individual words in a sentence"), but for the quiz it went straight to electrical transformers too, voltage and turns ratios and all. So that's 2 out of 3 models thinking of the electrical kind! The big gpt-oss-120b is still the only one that understood I meant AI.

**What I picked for StudyBuddy:** the big one, gpt-oss-120b. Both answered in under a second, so speed isn't an issue, and the big model understood what I meant. For a study buddy, getting the topic right matters more than saving 0.2 seconds, and on the free plan the extra cost doesn't touch me.

**What I learned:** a smaller model isn't always worse at simple questions (both nailed prompt 1), but it can miss the context when a word has two meanings. Bigger models are better at guessing what you actually meant.
