---
name: correct
description: >
  Use only when the user asks for this skill, or asks to stop agents from repeating a mistake in a
  repo.
---

# Correct

Agents in this repo keep making the same mistakes. Change the repo so the next agent can't make them, and so the right path is also the cheapest one.

Assume every contributor is an agent that sees only the files it opened, copies the nearest example, and takes the shortest path to a green build. It also steers around any cost it can see, such as a new dependency or a build it expects to break. Design the repo so a change that looks right from one file is right for the whole repo.

## 1. Find the mistake classes

Read recent commits, reverts, review comments, agent instruction files, and comments that explain workarounds. Group the mistakes into classes. A class counts once it has happened twice.

Search for every form a class takes, beyond the one in front of you: the same mistake made with another library, in another language, or in another part of the repo.

**Done when:** each class lists its occurrences by commit or PR, across every form you searched.

## 2. Read why in the sessions that made them

History shows what an agent did, and its session shows why. For each class, find the sessions that made it. Invoke the `find-transcript` skill with a phrase from the change, such as a file it added or its branch name, and enough days to reach it. When the session store has dropped it, look for another copy, such as the app that ran the session.

Read the agent's reasoning at the point where it chose the wrong path, and name the cause:

- It copied a nearby example.
- It never found the right path.
- It saw the right path and turned away. Name the cost it was avoiding.
- It made a call that belonged to a human. Name the step that let it decide alone.

**Done when:** each class has a cause quoted from a session, or is marked as inferred from history because no session was in reach.

## 3. Pick the highest level that works

Invoke the `principles` skill.

Work down the levels and stop at the first that removes the class. Levels 1 and 2 often pair: make the right path cheap, then make the wrong one fail.

1. **Architecture.** Give each piece of state one owner and each task one supported way. Hide internals so the wrong import fails. Replace hand-synced lists with one source of truth. Delete old ways and dead code an agent would copy. When the class can't be removed, still cut the cost that step 2 found pushing agents off the right path, such as with a helper that makes the right import one line, or by fixing the example agents copy.
2. **Types, then a check.** Make the bad state impossible to write. When bad code still compiles, add a lint or CI check whose error names the file, type, or function to use instead. Prefer one generic signal over a rule per instance, since a per-instance rule needs a new entry each time a new instance appears. When the pattern is already common, fail only when a change adds more.
3. **A test of the behavior.** Fix or delete any test that still passes when the behavior it checks breaks, or that fails when only the internals change.
4. **Docs or agent rules, only for judgment calls.** Nothing fails when an agent skips them.

When step 2 found an agent making a human's call alone, also fix the step that let it, such as the planning instruction that decides what goes to a human.

**Done when:** each class has its level, and a reason each higher level didn't work.

## 4. Size the scope

Start with the smallest scope you own that covers the occurrences you found, and widen it only when the evidence asks for more. Before you write the check, find out for that scope:

- **Who owns it.** Read the repo's code owners for every file the check changes. When the scope needs another team's review, invoke the `ask-me` skill and let the user choose the scope.
- **Whether the enforcer fails everywhere in it.** Look for settings that turn failures into warnings, projects that replace the shared config with their own, and generated sources the check would read before they exist.

**Done when:** the scope names its owners, and a violation fails the build in every project in it.

## 5. Fix and prove

Fix the most frequent classes now, one commit each. Prove each check before you propose it:

- It fails on a real past mistake: the code from just before a fix, with an error that names the fix.
- It passes on today's code across its whole scope.
- The same command runs locally and in CI.

An exception is for an occurrence you tried to fix and couldn't, and that failed attempt is its reason. It goes on the offending line, with the reason and a human's approval. Add an expiry date only when your team owns the fix. When only another team can fix it, name that team in the reason.

**Done when:** each check has its failing run on the past mistake and its passing run on today's code recorded, with the commands and their output, and each exception has its failed attempt recorded.

## 6. Keep the rule table

Pair each rule with what enforces it, in the agent instruction file that covers the check's scope. When no file covers that scope, invoke the `ask-me` skill before you create one, since a new file at the repo root loads in every session there.

When the user corrects you later, fix the mistake and add its rule. If the rule was already there and nothing enforces it, that's a repeat, so fix it at the highest level in the same change. Drop a rule once its mistake can't happen.

## Reply

For each class, give:

- its occurrences
- the cause, and the session you read it in
- the level you picked, and why each higher level didn't work
- the scope and its owners
- the proof
- what the check doesn't catch

End with each decision the user needs to make.
