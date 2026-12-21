# Day 1: What is an AI agent?

**Agent vs chatbot, in my words:** A chatbot just replies to what you ask. An agent can use tools, make decisions and take steps on its own to get a goal done.

**My circles (each one sits inside the one before it):**
- AI: Google Maps picking the fastest route, a chess app
- Machine learning: Gmail's spam filter, YouTube recommendations
- Deep learning: face unlock on my phone, Google Translate's voice mode
- Generative AI: ChatGPT, Gemini writing an email draft

**How an LLM works:** It guesses the next small piece of a word (a token), one at a time. It learns in three steps: reading a huge amount of text, then being taught to follow instructions, then people rating its answers so it gets better (RLHF).

**Same question, asked twice:**
I asked Gemini: "Give me 3 catchy names for an AI study buddy app." Then I asked the exact same thing in a new chat.
Answer 1: StudySpark, MindMate, Cramly
Answer 2: BrainPulse, StudySpark, QuizWhiz AI
What changed: Only StudySpark showed up both times. The other two names were completely different, and the descriptions were worded differently too. Same question, different answer, because the model picks each next word with a bit of randomness.

**A hallucination I caught:**
I asked: ___
It said: ___
What's actually true: ___
