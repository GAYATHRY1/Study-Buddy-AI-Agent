# Day 4: Prompt templates and my first chain

**Workflow vs agent, in one line:** in a workflow I decide the steps and their order (explain, then make revision points), while in an agent the model decides for itself which steps to take.

**Prompt templates, in my words:** a prompt with blanks, like a form. I write it once with spaces like `{topic}` and `{level}`, and StudyBuddy fills them in every time. All the prompt text now lives in the templates in `studybuddy/chains.py`, not in the code that calls them.

**A chain, in my words:** steps joined with `|`, where the output of one step goes straight into the next. This pipe style is called LCEL:

`prompt template | model | output parser`

The template fills the blanks, the model answers, and `StrOutputParser` keeps just the text.

**What I built today** (`studybuddy/chains.py`):
- `explain_chain`: explains any topic at school, college or professional level
- `study_chain`: a two-step workflow. Step 1 explains the topic, step 2 turns the explanation into 3 revision points

and `day04_challenge.py`, which runs them and uses `.batch()` to send several inputs at once.

**Same topic, three levels** (attention in transformers, all three with one `.batch()` call in 1.1s):
- School: a recipe again! When you add later ingredients you keep "preheat oven" in mind, and attention is the model's "focus-meter" for the words that matter most.
- College: query, key and value vectors, scaled dot-product, softmax, weighted sum, multi-head and self-attention.
- Professional: the full formula, causal masking for generation, and the trade-off: attention costs O(N²) with sequence length, so long texts eat memory.

**My revision points** (study_chain on 3 topics at college level, `.batch()`, 1.4s for all six model calls):

Tokens
- Tokens are the smallest text units a model reads or writes, often sub-word pieces like "un-" or "##breakable".
- Each token maps to an integer ID in a fixed vocabulary (30,000 to 100,000 entries) and is looked up as a dense embedding vector.
- Model limits (e.g., 2048 tokens) define sequence length, and generation proceeds token by token, predicting the next ID each step.

Temperature
- Low temperature (below 1) concentrates probability on the top tokens, so output is more deterministic and less creative.
- High temperature (above 1) flattens the distribution, so output is more random and imaginative, but can become incoherent.
- Temperature 1 means no scaling; the typical range people tune is 0.6 to 1.2.

Context window
- The context window is the slice of text a model can "see" at one time.
- When input is too long, older tokens are dropped or the text is cut off, but chunking can split long documents into overlapping windows.
- Larger windows keep more context but need more memory and compute.

**The bugs I hit on the way (my favourite part):**
1. My first prompt listed all three level styles at once, and the model got confused and wrote school, college AND professional in one answer. Fix: only the chosen level's style goes into the prompt.
2. I asked about "temperature" and got a physics lesson: kinetic energy, Kelvin and a cooling cup of coffee! Same thing as Day 3's electrical transformers. Fix: the prompt now says "in the context of generative AI". After that it explained the LLM temperature setting perfectly.

**What I learned:** a template saves me rewriting the same long prompt, and the wording inside it matters a lot. The model only knows what I tell it, so leaving out the subject gave me the wrong kind of temperature. A chain just passes each step's answer to the next one, and `.batch()` makes running many topics almost as fast as running one.
