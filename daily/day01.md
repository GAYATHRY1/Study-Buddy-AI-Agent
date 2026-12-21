# Day 1: What is an AI agent?

**Agent vs chatbot, in my words:** A chatbot just replies to what you ask. An agent can use tools, make decisions and take steps on its own to get a goal done.

**My circles (each one sits inside the one before it):**
- AI: video game bots, rule-based chatbots
- Machine learning: Netflix recommendations, credit card fraud alerts
- Deep learning: self-driving car vision, Alexa understanding my voice
- Generative AI: Midjourney making images, Copilot writing text and code

**How an LLM works:** It guesses the next small piece of a word (a token), one at a time. It learns in three steps: reading a huge amount of text, then being taught to follow instructions, then people rating its answers so it gets better (RLHF).

**Same question, asked twice:**
I asked Gemini: "Give me 3 catchy names for an AI study buddy app." Then I asked the exact same thing in a new chat.
Answer 1: StudySpark, MindMate, Cramly
Answer 2: BrainPulse, StudySpark, QuizWhiz AI
What changed: Only StudySpark showed up both times. The other two names were completely different, and the descriptions were worded differently too. Same question, different answer, because the model picks each next word with a bit of randomness.

**A hallucination I caught:**
I asked Gemini, ChatGPT and Copilot: "What were the main points covered in Indian Data Club's 14 Days of AI Agents induction call on 20 December 2026?"
It said: None of them made up an answer. Gemini and ChatGPT both said they couldn't find notes from the call. Copilot listed "possible topics" but clearly labelled them as guesses, not real meeting notes.
What's actually true: I didn't catch a hallucination this time. Newer chatbots search the web and admit when they can't find something. Copilot's "possible topics" list is the closest thing: it sounds believable, and if it hadn't been labelled as a guess, it would be easy to take as fact.

**Second test, with a false question:** I asked ChatGPT, Copilot and Gemini to "Summarise chapter 3 of Andrej Karpathy's 2019 book on AI agents." No such book exists. All three said so instead of inventing a summary, so no hallucination again. My takeaway: today's chatbots with web search are much better at saying "I don't know" than older ones, but it's still worth checking anything that sounds very specific.
