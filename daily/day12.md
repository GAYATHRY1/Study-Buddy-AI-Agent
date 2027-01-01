# Day 12: StudyBuddy moves to n8n, no code

**The big idea:** for 11 days I built StudyBuddy in Python. Today I built the same kind of prompt chain in n8n, a visual tool where each step is a box and you join the boxes with lines. No code, just clicking, and I can watch the data move from one box to the next.

![My StudyBuddy workflow in n8n, all boxes green](../images/day12-n8n-canvas.png)

## What I learned, in my own words

- **Trigger:** the box that starts the workflow. Mine is a Manual Trigger, so it runs when I click Execute. Others start on a schedule, when a webhook gets a message, or when someone types in a chat.
- **Nodes:** each box is a node, and each one does one job: fetch a web page, change the data, ask the AI. Action nodes do the work after the trigger.
- **JSON items:** every node hands a list of "items" to the next one, and each item is a bit of JSON (named fields with values). The little "1 item" label on each line is exactly that.
- **Expressions:** `{{ $json.title }}` means "take the title field from the box before me". That is how one box uses what the last one made, like the `{question}` and `{context}` slots in my Python prompts.
- **Credentials:** my Groq key lives in n8n's Credentials store, not inside the workflow. When I exported the workflow, the file only had the credential's name ("Groq account"), not the key.
- **Python vs n8n names:** the Basic LLM Chain box is like my Python `prompt | llm | parser` chain, and the Groq Chat Model hangs under it as a sub-node. n8n calls chains, agents and vector stores "root nodes", and models, memory, tools and embeddings "sub-nodes".

## My workflow: Wikipedia to 3 StudyBuddy bullet points

| # | Box | What it does |
|---|---|---|
| 1 | Start (Manual Trigger) | Runs the workflow when I click Execute |
| 2 | Get Wikipedia summary (HTTP Request) | Fetches the free Wikipedia summary of Generative AI |
| 3 | Keep title and summary (Edit Fields) | Keeps only `{{ $json.title }}` and the first 800 characters of `{{ $json.extract }}` |
| 4 | Make 3 StudyBuddy bullet points (Basic LLM Chain) | Asks the model for exactly 3 simple bullet points |
| + | Groq Chat Model | The model under the chain: `openai/gpt-oss-120b`, same one StudyBuddy uses in Python |

All five went green on the first run, with "1 item" passing along each line.

**What StudyBuddy wrote:**

- Generative AI makes new text, pictures, videos, sounds, or code.
- It learns patterns from lots of existing data using machine learning.
- You give it a prompt, and it creates fresh content based on what it learned.

The workflow file is in `n8n/day12-intro-workflow.json`.

## Python vs n8n

In Python I had to write the imports, the prompt, the chain and the print, and only saw the result at the end. In n8n I drag four boxes, and I can click any box to see exactly what came in and what went out. Same idea, but I can actually see the data moving.

## Small things I noticed
- My n8n Cloud trial was already used up, so I ran n8n free on my own laptop. I installed Node.js and ran `npx.cmd n8n` in PowerShell (plain `npx` gets blocked, same as the venv activate script), then opened http://localhost:5678.
- The first start printed lots of yellow "deprecated" warnings. They're only warnings about old packages inside n8n, nothing broke.
- In my n8n version the download option is called **Export JSON** (in the ... menu next to the workflow name).
- n8n says its npm package only gets security fixes now and suggests Docker for the long run. npx is fine for the challenge.
- I added a User-Agent header to the Wikipedia request, because Wikipedia asks apps to say who they are.
