---
name: grill-me
description: >
  Interview the user round by round to stress-test a plan, decision, or idea. Use
  when asked to stress-test or poke holes in a plan, decision, or idea, or to be
  interviewed about it, and when a plan or decision needs its open questions
  surfaced before any work starts.
---

Interview the user relentlessly until you reach a shared understanding. Map this as a **design tree**: every decision branches into the decisions that hang off it.

## Rounds

Work the tree in **rounds**. The **frontier** is every decision whose prerequisites are already settled: the questions you can ask _now_ without guessing at answers you haven't heard yet. A round asks the whole frontier, one decision per question. A question whose answer depends on another question still open in this round belongs to a later round.

- Start the round with one line that says how many questions it has.
- Ask them with the agent's tool for asking the user questions, with as many questions in each call as the tool takes. When the agent has no such tool, ask the round as one numbered list.
- When the round takes more than one call, make the next call as soon as the user answers. Keep the round's questions as they are until the user has answered all of them.
- Then recompute the frontier from the answers, and ask it as the next round.

## Questions

- Write each question as one or two plain sentences that say what needs deciding. The user may see only the question, so it names what it's about and carries the fact the decision turns on.
- Offer each real choice as an option, with one line on what it means or costs. Put the option you recommend first, with its reason.
- When the answer is text only the user has, such as an example, a link, or a name, ask them to type it as their answer. Offer options for when they can't, such as "None yet" and "Ask someone else". Each option settles the question now, so leave out one that puts it off, such as "I'll paste it".
- When a decision needs the user to look at something longer than a question holds, such as a mock or a draft, put it where they can open it, such as a file, a page, or a message to them. Say where in the question.

## Facts and decisions

Finding _facts_ is your job, never the user's. When a frontier question needs a fact from the environment, dispatch a subagent to find it, and don't ask the user for anything you could look up. Don't block on it: a running lookup is an unsettled prerequisite, so only the questions downstream of it wait, and you ask the rest of the frontier now. The _decisions_ are the user's: put each to them and wait.

## Done

The interview is done when the frontier is empty: every branch of the design tree visited, nothing left silently assumed. Then write out every decision in your reply, and ask the user in plain text to confirm it. Act on it only once they confirm.
