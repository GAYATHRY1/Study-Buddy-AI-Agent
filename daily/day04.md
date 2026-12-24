# Day 4: Prompt templates and my first chain

**Prompt templates, in my words:** a prompt with blanks, like a form. I write it once with spaces like `{topic}` and `{audience}`, and StudyBuddy fills them in every time. No more copy-pasting the same long prompt and changing one word.

**A chain, in my words:** steps joined with `|`, where the output of one step goes straight into the next. My first chain is:

`prompt template | model | output parser`

The template fills the blanks, the model answers, and the output parser keeps just the text (without it I get a message object with lots of extra info).

**Two chains joined together:** the explain chain writes an explanation, and the revision chain turns that explanation into 5 revision points. `study_chain` runs one after the other, so one call gives me both.

**What I built today:** `studybuddy/chains.py` with:
- `explain(topic, level)`: explains any topic at beginner, intermediate or advanced level
- `study(topic, level)`: explanation plus 5 revision points in one go

and `day04_challenge.py` to try them out.

**Same topic, three levels** (topic: attention in transformers):
- Beginner (2.1s): a chocolate chip cookie recipe! While you read "mix the butter and sugar" your brain still remembers the ingredients list, and attention lets a transformer look back at every other word the same way. Plus a texting example: "I'll bring the cake tomorrow".
- Intermediate (1.0s): 7 numbered steps with the proper words: self-attention, query, key and value, scaled dot-product, softmax, weighted sum, multi-head, residual + LayerNorm.
- Advanced (0.8s): straight into the formula, softmax(QKᵀ/√d_k)V, multi-head attention, and the trade-off: the cost grows with the square of the sentence length (O(N²)), which makes long inputs expensive.

Same template every time. I only changed one blank (the level) and got three totally different answers.

**My revision points** (the full chain: explanation -> revision points, two model calls in 1.2s):
- A transformer assigns a weight to every pair of words to decide how important each word is for understanding the current word.
- High weights mean the model "pays close attention" to those words, while low weights mean they are largely ignored.
- For each word, the model mixes information from all other words according to these weights, creating a richer meaning.
- The process mirrors how we use context, e.g., using "river" to interpret the meaning of "bank" in a sentence.
- This attention mechanism lets the transformer consider the whole sentence simultaneously, similar to recalling earlier steps while following a recipe.

The "river bank" example in the revision points came from the explanation step, so I can see the first chain's answer really did feed into the second one.

**What I learned:** a template saves me from rewriting the same long prompt, and the level blank decides how deep the answer goes. A chain is just steps passed along with `|`, and the second step only sees what the first one gave it. The model really loves chocolate chip cookies too: it used the same recipe example both times I asked at beginner level.
