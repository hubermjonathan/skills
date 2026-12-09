---
name: git
description: >
  Branch, worktree, commit, and post-merge cleanup conventions. Use when making a branch
  or worktree, committing, pushing, or merging a PR or learning that one merged.
---

The user's instructions on naming win over everything below. These are the defaults.

## Names

- Worktree: `<1-5-word-kebab-task-desc>`.
- Branch: `jon/<1-5-word-kebab-task-desc>`, or `jon/<worktree-name>` inside a worktree.
- Commit: `<scope>: <description>`, with a subject line of 50 characters at most. The scope is the service, project, or area touched. No body unless the user asks.

## Branches and worktrees

- Never commit on the default branch. Branch first.
- Base new work on a fresh default branch: `git fetch` first and branch from `origin/<default>`, not a stale local copy.
- Create the branch with `--no-track`, as in `git switch -c <branch> --no-track origin/<default>`, and set its upstream on the first push with `git push -u origin <branch>`.

## Commits

- One logical change per commit.
- Check `git status` and stage explicit paths. Never commit working files, local settings, or build output.
- If a pre-commit hook fails, such as a secret scanner, fix the cause. Never pass `--no-verify`.
- Push only when the user asks or the calling skill needs it.
- Once a PR is open, add commits instead of rewriting history, and bring in the base with `git fetch` and `git merge origin/<base>` rather than a rebase. Rebase only when the user asks, then push with `--force-with-lease`, never `--force`.

## After a PR merges

Clean up a PR's branch as soon as you merge the PR or learn that the user merged it. The merge is the user's approval, so go ahead without asking.

1. `git fetch --prune`.
2. If the remote branch is still there, move each open PR based on it to the default branch first, since deleting a PR's base branch closes the PR. List them with `gh pr list --base <branch>`, and run `gh pr edit <n> --base <default>` on each. Then delete the branch with `git push origin --delete <branch>`.
3. Remove the PR's worktree with `git worktree remove`, then its local branch with `git branch -D`. Leave either one in place if it has uncommitted changes or commits the PR doesn't hold, and tell the user.
4. Update the local default branch with `git pull --ff-only` in the checkout that has it.
