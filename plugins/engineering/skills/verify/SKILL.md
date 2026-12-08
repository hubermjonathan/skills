---
name: verify
description: >
  Prove a change works before anyone reviews it: it builds, passes the checks CI
  will run, and does what its ticket and PR say, then write the evidence for the
  PR body. Use before opening or pushing to a PR, after changing code to address
  feedback, and when asked to verify, test, or prove a change.
---

# Verify

Prove the change works, and write the evidence that shows it. A claim with no proof is a finding, not a pass.

## Run it blind

Spawn a background subagent for the steps below, so the agent that wrote the change doesn't grade it. Invoke the `writing-for-agents` skill for its prompt. Give it the branch, the base, the ticket, and the claims to prove, and nothing of the session's reasoning. The claims are the ticket's asks, plus the PR body's `Why` and `Change` when there is a body. If your agent has no subagents, run the steps yourself and say so in the report.

The verifier never edits the change. It runs, records, and reports. Fixing is the caller's job, and the caller runs this skill again after a fix.

Verify a commit, not a working tree. If there are uncommitted changes, stop and ask the caller to commit them, since the evidence names the commit it ran on.

## 1. Builds and passes CI

Run locally every check CI will run on this diff. Find them in the repo's CI config: the workflows and commands that trigger on a PR touching these files. When the repo has its own skill for verifying it, invoke that skill too. It names the checks and how to run them locally.

A check that needs CI's own setup, such as its credentials or runner image, and can't run here is "couldn't run", with its error. That isn't a failure of the change.

**Done when:** every check has passed, failed, or couldn't run on the current commit, with its output recorded.

## 2. Does what it says

Prove each claim one of these ways:

- **A test that fails on the base and passes on the head.** In a temporary worktree at the base, add only the diff's test files, and run them. They fail there and pass on the head. A test that passes on both proves nothing about the claim.
- **A probe:** a throwaway script outside the repo that exercises the change and prints the result.

**Done when:** every claim is proven or listed as unproven.

Everything here runs locally. Testing the change deployed, such as on staging, is a separate skill, which the caller runs when it needs that proof.

## 3. Evidence

When no check failed and every claim is proven, write the `Checks and claims` part of the PR body's `Evidence` section. Invoke the `open-pr` skill for its format, and follow only its rules for that part: the commit it ran on, the real output for each check and claim, trimmed to the lines that show the result, and each check that couldn't run, with its error. If the PR is open, replace only that part. Otherwise return it to the caller.

## Report

One line per check and claim: passed, failed, couldn't run, or unproven. Give the output for anything that didn't pass. The caller decides what to fix.
