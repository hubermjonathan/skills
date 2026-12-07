---
name: review-code
description: >
  Review a pull request or diff against the ticket that asked for it, then
  optionally address the findings. Use when asked to review a PR or a set of
  changes, or to check a change against its ticket.
---

Review what was asked for against what was built.

1. Get the ask: the ticket linked in the PR body, title, or branch. With no ticket, use the PR description.
2. Get the diff live from git: `git fetch`, then `git diff origin/<base>...<head>`. Not `gh pr diff`.
3. Read the review already on the PR, from humans and automated reviewers: invoke the `comment-pr` skill for where it lives. Their points are findings on equal footing with yours. Deduplicate.
4. Stay blind when reviewing your own work: judge against the ticket and the diff, not your plan or your reasons. Subagent prompts may quote the ticket and the diff but never your theories about the intended design.
5. Review for:
   - ticket compliance: every ask addressed, nothing extra built
   - correctness: bugs, broken edge cases, wrong assumptions
   - simplicity: a smaller way to get the same result
6. Back every finding by reading the code. Drop what you cannot back.
7. When the user wants several independent reviewers, invoke the `swarm` skill. Frame it as a race of N reviewers (default 3) on identical, blind briefs: the ticket text and the diff command, plus steps 5 and 6 of this skill, and nothing about intended design. Use the `majority` selection rule, then back each surviving finding yourself with step 6 before reporting it.

## Output

Findings ranked most severe first. Each one: `file:line`, what is wrong, a concrete failure scenario, the suggested fix, and its source (you or a named reviewer).

## Addressing findings

Only when the user asks:

- Fix what is worth fixing: invoke the `write-code` skill for the smallest change. Decline the rest with a reason.
- Write every finding and its outcome to a working file named `<pr-number>-review.md`.

Never post review comments, approve, or request changes unless the user asks. To post comments, invoke the `comment-pr` skill, and invoke the `technical-writing` and `unslop` skills on each one.
