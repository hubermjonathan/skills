---
name: find-transcript
description: >
  Use when a skill or task needs this session's transcript file, or needs to find or
  read past sessions.
---

# Find a transcript

Each agent keeps its session transcripts in a session store. An app that runs agents may also keep its own copy of each session in a database, which can outlast the agent's store. `scripts/find-transcript.sh`, relative to this skill's directory, holds the stores it knows. To search others, set `TRANSCRIPT_DIRS` to their directories, colon-separated.

## This session's transcript

    scripts/find-transcript.sh "<a distinctive phrase from this conversation's first user message>" [days]

It searches session files changed in the last `days`, 2 by default, newest first, and prints the first one that holds the phrase. When the match is in a database, it writes that session to a JSONL file and prints the file's path. It prints nothing from any other session. When nothing matches it exits 1: set `TRANSCRIPT_DIRS` to your agent's session store if you know it, and retry. If it still finds nothing, tell the caller the transcript is out of reach.

## The session stores

    scripts/find-transcript.sh --stores

It prints every store on one colon-separated line, ready to pass as `TRANSCRIPT_DIRS`.
