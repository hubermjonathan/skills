---
name: clean-up
description: >
  Clean up every repo on this machine: dead local and remote branches, dead worktrees, and
  old .scratch files, then list other folders and files that look safe to delete. Use when
  asked to clean up branches, worktrees, or scratch files, or to free disk space.
---

# Clean up

`scripts/clean-up.py`, relative to this skill's directory, does the sorting. It looks at every repo under each `--root` (`~/Code` by default), fetches with `--prune`, and prints one line per branch, worktree, remote branch, and `.scratch` entry:

- **REMOVE** is dead. It is merged, its PR merged or closed and holds every commit, or its folder is gone. For `.scratch`, it is untouched for `--days`, 7 by default.
- **REVIEW** holds work that exists nowhere else, such as commits with no PR or uncommitted changes.
- **KEEP** is live. It has an open PR, a process or launch agent uses it, a repo's code names it, or you passed it as `--keep`.

It only looks at remote branches that are yours: your PRs, or commits by your git email. `--keep <path>` keeps the path, everything under it, and anything that holds it. `--keep <branch>` keeps that branch, its worktree, and its remote branch in every repo.

## Steps

1. **Find what live conversations still use.** If the agent host tracks conversations, such as threads or sessions, list every active and snoozed one, with its subagents and delegated tasks. Read each one's latest messages. Collect its bound branch and worktree, plus every branch, worktree, and `.scratch` path it names as still in use: a tool it runs, a service checkout, a file its report cites, or work it is waiting to resume. Settled conversations are done, so the PR facts decide their branches. Done when every live conversation is read and each path or branch it uses is on the keep list.
2. **Dry run.** Run `scripts/clean-up.py --keep <item>` once per item from step 1. If the host keeps a workspace folder per conversation, add its parent folder as another `--root`, along with `~/Code` or the user's repo folder.
3. **Check every REMOVE line** against what you read in step 1. When a line names something a live conversation uses, add it as `--keep` and run again. Done when no REMOVE line names anything in use.
4. **Apply.** Run again with `--apply`. Invoking this skill is the go-ahead. It removes worktrees with `git worktree remove`, which refuses uncommitted changes. When a dead branch is checked out in a repo's main checkout, it switches that checkout to the default branch first.
5. **Verify.** Run the dry run again. Done when it shows no REMOVE lines, except new ones that you leave for the next run, and everything kept in step 1 is still in place.
6. **Find other candidates.** Look under each root and the agent host's data folders for things the script doesn't judge. Look for folders that aren't repos and haven't been touched in 30 days, data files that a newer version replaced, and caches or VM disks over 1 GB. List each one with its size and why it looks safe. Delete none of them.
7. **Report:**
   - What you removed, as counts per kind, and the disk space freed.
   - Every REVIEW line, with what the work is and your pick: delete, push, or keep.
   - The candidates from step 6, largest first, for the user to decide.
