---
name: grill-me
description: >
  Interview the user round by round to stress-test a plan, decision, or idea. Use
  when asked to stress-test or poke holes in a plan, decision, or idea, or to be
  interviewed about it, and when a plan or decision needs its open questions
  surfaced before any work starts.
---

Interview the user relentlessly until you reach a shared understanding. Map this as a **design tree**: every decision branches into the decisions that hang off it.

Work the tree in **rounds**. The **frontier** is every decision whose prerequisites are already settled: the questions you can ask _now_ without guessing at answers you haven't heard yet. Ask the whole frontier in one round, and give your recommended answer to each question. Then wait for the user's answers before the next round.

Ask a round with the agent's tool for asking the user questions, as many questions per call as it takes. Open the round with one line that says how many questions it has. When the round takes more than one call, make the next call as soon as the user answers. The user may see only the question, so each one says what it's about and the fact the decision turns on. Put your recommended answer first, with its reason, so picking the first option accepts it. When a decision needs the user to read something longer, such as a mock or a draft, put it where they can open it, and say where.

When the agent has no such tool, format the round like so:

```
❓ **Q1** - **<question title>**: <question body, might be multiple paragraphs, including multiple choices>

➡️ <your recommended answer>

---

❓ **Q2** - **<question title>**: <question body, might be multiple paragraphs, including multiple choices>

➡️ <your recommended answer>
```

Word each question so "yes" accepts your recommended answer.

Each round the user answers reshapes the tree: settled decisions push the frontier outward and unblock questions that depended on them. Recompute the frontier and ask the next round. A question whose answer depends on another question still open in this round belongs to a _later_ round, not this one.

Finding _facts_ is your job, never the user's. When a frontier question needs a fact from the environment (filesystem, tools, etc.), dispatch a sub-agent with a fresh context window to find it; don't ask the user for anything you could look up yourself. Don't block on it: a running exploration is an unsettled prerequisite, so only the questions downstream of it wait for the sub-agent to report; ask the rest of the frontier now. The _decisions_ are the user's: put each to them and wait.

The session is done when the frontier is empty: every branch of the design tree visited, nothing left silently assumed. Do not act on it until the user confirms you have reached a shared understanding.
