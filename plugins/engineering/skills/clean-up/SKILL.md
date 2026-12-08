---
name: clean-up
description: >
  Clean up every repo on this machine: dead local and remote branches, dead worktrees, and
  old .scratch files, then list other folders and files that look safe to delete. Use when
  asked to clean up branches, worktrees, or scratch files, or to free disk space.
---

# Clean up

`scripts/clean-up.py`, relative to this skill's directory, does the sorting. It looks at every repo under each `--root` (`~/Code` by default), fetches with `--prune`, and prints one line per branch, worktree, remote branch, and `.scratch` entry:

- **REMOVE** is dead. It is merged, its PR merged and holds every commit, or its folder is gone. A local branch whose PR closed unmerged is dead too, since the PR keeps its commits. For `.scratch`, it is untouched for `--days`, 7 by default.
- **REVIEW** holds work that exists nowhere else, such as commits with no PR or uncommitted changes. A remote branch whose PR closed unmerged is REVIEW, because people close a PR and keep its branch on purpose.
- **KEEP** is live. It has an open PR, a process or launch agent uses it, a repo's tracked code names it, or you asked to keep it.

It only looks at remote branches that are yours: your PRs, or commits by your git email. A kept path keeps itself, everything under it, and anything that holds it. A path relative to a root resolves against it. A kept branch name keeps that branch, its worktree, and its remote branch in every repo.

## Steps

1. **Find what live conversations still use.** If the agent host tracks conversations, such as threads or sessions, list every one that isn't settled or archived, with its subagents and delegated tasks. A child is live when its top-level conversation is. Read each one's latest messages, then the state files, handoff notes, and prompts they point to. Write one line in a keep file for each of these:
   - Its bound branch and worktree. When the bound worktree is already gone, keep the branch anyway.
   - Every branch, worktree, and file it names as still in use: a tool it runs, a service checkout, a file its report cites, or work it waits to resume. Write paths as the conversation does, relative to a repo folder or with `~`. Name the files, not the repo folder that holds them, since keeping a repo's folder keeps all of its `.scratch`.
   - Every decision it records to keep something, such as remote branches the user asked to keep. A recorded decision also covers settled conversations' branches. Otherwise PR facts decide those.

   Done when every live conversation, and every file its messages point to, is read.
2. **Dry run.** Run `scripts/clean-up.py --keep-file <file>` once. Besides the fetch, it changes nothing. If the host keeps a workspace folder per conversation, pass that folder's parent as another `--root`, along with the user's repo folder.
3. **Check every REMOVE line** against what you read in step 1. When a line names something a live conversation uses, add it to the keep file and run again. Done when no REMOVE line names anything in use.
4. **Apply.** Run again with `--apply`. Invoking this skill is the go-ahead. It removes worktrees with `git worktree remove`, which refuses uncommitted changes. When a dead branch is checked out in a repo's main checkout, it switches that checkout to the default branch first. It moves `.scratch` entries to the Trash when there is one, so a mistake can be undone.
5. **Verify.** Run the dry run again. Done when it shows no REMOVE lines, except new ones that you leave for the next run, and everything on the keep file is still in place.
6. **Find other candidates.** Look under each root and the agent host's data folders for things the script doesn't judge. Look for folders that aren't repos and haven't been touched in 30 days, data files that a newer version replaced, and caches or VM disks over 1 GB. List each one with its size and why it looks safe. Delete none of them.
7. **Report:**
   - What you removed, as counts per kind, and the space it frees once the Trash is emptied.
   - Every REVIEW line, with what the work is and your pick: delete, push, or keep.
   - The candidates from step 6, largest first, for the user to decide.
