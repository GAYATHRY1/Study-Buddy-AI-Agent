# StudyBuddy (14 Days of AI Agents)

Hi! This is my repo for the 14 Days of AI Agents challenge by Indian Data Club and Codebasics.

I'm building StudyBuddy, a small AI study assistant to help me learn generative AI itself: how LLMs work, how they're trained, what transformers are and where these tools go wrong. Over the next two weeks it'll grow from one simple AI call into something that explains these ideas at my level, makes flashcards and quizzes, chats with me about my own notes and shows where each answer came from. I'm not a developer, so this is me learning in public, one day at a time.

My daily notes are in the daily/ folder.

## StudyBuddy v0.1: the web app (Day 7)

On Day 7 StudyBuddy became a small web app built with Streamlit. It has three parts:

- **Chat:** talk to StudyBuddy and it remembers the conversation (the Day 6 memory and persona)
- **Explain:** type a topic in the sidebar, pick a level, and get an explanation plus 3 revision points
- **Flashcards:** 5 flashcards on any topic, click a question to see the answer

![StudyBuddy v0.1 showing flashcards on tokens](images/studybuddy-v0.1-flashcards.jpg)

To run it yourself:

1. Install the packages: `pip install -r requirements.txt`
2. Copy `.env.example` to `.env` and put your own free Groq key in it
3. Start the app: `streamlit run app.py`

It opens in your browser at http://localhost:8501.

