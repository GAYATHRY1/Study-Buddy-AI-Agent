# Day 13: StudyBuddy v0.3, my first AI Agent in n8n

**The big idea:** yesterday's workflow had fixed steps. I decided the order and n8n ran it. Today StudyBuddy became an AI Agent: I give it a brain (the chat model), a memory and some tools, and it decides by itself which tool to use for each question.

![StudyBuddy agent in n8n chat, remembering my topic](../images/day13-chat-memory.png)

## What I learned, in my own words

- **Basic LLM Chain vs AI Agent:** a chain is a fixed pipeline, same steps every time. An agent reads the question, thinks, picks a tool if it needs one, looks at the result and loops until it has an answer.
- **The three things under an agent:**
  - **Chat Model = the brain.** Mine is Groq `openai/gpt-oss-120b`, same as StudyBuddy in Python.
  - **Simple Memory = what it remembers.** It keeps the last 5 messages of the chat session (context window length 5, n8n's default), so I can refer back to something I said earlier.
  - **Tools = the hands.** Wikipedia for facts and dates, Calculator for maths.
- **System Message:** this is where I tell the agent who it is and when to use each tool. Clear rules here = the agent picks the right tool.
- **Execution logs:** in the Executions tab I can open any chat message and see every step: memory loaded, model called, which tool ran and what it returned.

## My workflow

| Box | What it does |
|---|---|
| When chat message received (Chat Trigger) | Starts the agent every time I type in n8n's chat |
| StudyBuddy Agent (AI Agent) | Reads my message, decides what to do, writes the answer |
| Groq Chat Model | The brain under the agent |
| Simple Memory | Remembers the last 5 messages |
| Wikipedia | Tool for background facts, names and dates |
| Calculator | Tool for any arithmetic |

**StudyBuddy's System Message:**

```
You are StudyBuddy, a friendly AI study assistant for a beginner learning generative AI.

Rules:
1. Use the Wikipedia tool whenever you need background facts, names or dates. Don't guess them.
2. Always use the Calculator tool for any arithmetic instead of working it out yourself.
3. Keep explanations clear, beginner-friendly and under 150 words, in simple words.
4. Remember what the learner tells you (like the topic they're studying) and use it in later answers.
5. End every explanation with one short check-your-understanding question.
```

The workflow file is in `n8n/day13-studybuddy-agent.json` (my Groq key stays in n8n credentials, only the credential name is in the file).

## My 4 test chats

| # | What I typed | What it's testing | What came back |
|---|---|---|---|
| 1 | Hi! Today I'm studying generative AI, especially transformers. | Telling it my topic | A simple transformer explainer (tokens, self-attention, parallel processing, positional encoding) + a check question |
| 2 | Who introduced the Transformer paper and when? | A fact, so Wikipedia | "Attention Is All You Need", Vaswani and 7 co-authors at Google, 2017 + a check question |
| 3 | If an attention matrix is 512 by 512, how many cells is that? | Maths, so Calculator | 262,144 cells + "what if it's 1024 × 1024?" |
| 4 | What topic did I say I'm studying today? | Memory | "You mentioned you're studying the Transformer architecture" + a check question |

For message 4 the log shows just Simple Memory and the Groq Chat Model, no tool (that's the screenshot above). So the agent answered from memory and didn't reach for a tool it didn't need. Next I'm opening the Executions log for messages 2 and 3 to see Wikipedia and Calculator being picked.

Every answer ended with a check-your-understanding question, just like the System Message asked.

## Fixed workflow or AI Agent? My rule

**If I already know the steps, I build a workflow. If the steps depend on the question, I let an agent decide.**

## Small things I noticed
- This is a second workflow in n8n, not extra boxes on Day 12's one. Both sit side by side in the Overview list.
- n8n runs on my laptop: `npx.cmd n8n` in PowerShell, then http://localhost:5678. Closing PowerShell stops n8n.
