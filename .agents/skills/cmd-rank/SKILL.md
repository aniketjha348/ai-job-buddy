---
name: cmd-rank
description: >
  Batch-scores scraped postings against the fit framework. This is a cross-runtime pointer skill that delegates to
  .claude/commands/rank.md. Triggers on: rank.
context: fork
---

# /rank — Cross-Runtime Pointer

This skill delegates to the canonical `/rank` command specification.

## Execution

1. Read `.claude/commands/rank.md` and follow the workflow defined there.
2. Translate Claude Code tool names using `.agents/TOOL_GLOSSARY.md`.

## Arguments

The user's message may include arguments. In Claude Code, user input arrives via
`$ARGUMENTS`. In other runtimes, extract the equivalent from the user's
conversational message.
