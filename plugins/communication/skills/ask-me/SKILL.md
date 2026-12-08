---
name: ask-me
description: >
  Ask the user questions with the agent's question tool, each with your pick first.
  Use only when the user asks for this skill or to be asked with the question tool,
  or when another skill says to invoke it.
---

Ask with the agent's tool for asking the user questions, as many questions per call as it allows. When the questions take more than one call, make the next call as soon as the user answers.

- The user may see only the question, so each one says what it's about and the fact the decision turns on.
- Put your pick first, with its reason, so picking the first option accepts it.
- When a question needs the user to read something longer, such as a mock or a draft, put it where they can open it, and say where.

When the agent has no such tool, ask in one message, like so:

```
❓ **Q1** - **<question title>**: <question body, might be multiple paragraphs, including multiple choices>

➡️ <your pick>

---

❓ **Q2** - **<question title>**: <question body, might be multiple paragraphs, including multiple choices>

➡️ <your pick>
```

Word each question so "yes" accepts your pick.
