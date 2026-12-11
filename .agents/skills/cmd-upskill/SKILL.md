---
name: cmd-upskill
description: >
  Maps skill gaps and builds a learning plan. This is a cross-runtime pointer skill that delegates to
  .claude/commands/upskill.md. Triggers on: upskill.
context: fork
---

# /upskill — Cross-Runtime Pointer

This skill delegates to the canonical `/upskill` command specification.

## Execution

1. Read `.claude/commands/upskill.md` and follow the workflow defined there.
2. Translate Claude Code tool names using `.agents/TOOL_GLOSSARY.md`.

## Arguments

The user's message may include arguments. In Claude Code, user input arrives via
`$ARGUMENTS`. In other runtimes, extract the equivalent from the user's
conversational message.
