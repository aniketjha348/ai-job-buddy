---
name: cmd-add-portal
description: >
  Generates a search skill for a job board. This is a cross-runtime pointer skill that delegates to
  .claude/commands/add-portal.md. Triggers on: add-portal.
context: fork
---

# /add-portal — Cross-Runtime Pointer

This skill delegates to the canonical `/add-portal` command specification.

## Execution

1. Read `.claude/commands/add-portal.md` and follow the workflow defined there.
2. Translate Claude Code tool names using `.agents/TOOL_GLOSSARY.md`.

## Arguments

The user's message may include arguments. In Claude Code, user input arrives via
`$ARGUMENTS`. In other runtimes, extract the equivalent from the user's
conversational message.
