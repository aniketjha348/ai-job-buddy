---
name: cmd-reset
description: >
  Wipes profile data or documents. This is a cross-runtime pointer skill that delegates to
  .claude/commands/reset.md. Triggers on: reset.
context: fork
---

# /reset — Cross-Runtime Pointer

This skill delegates to the canonical `/reset` command specification.

## Execution

1. Read `.claude/commands/reset.md` and follow the workflow defined there.
2. Translate Claude Code tool names using `.agents/TOOL_GLOSSARY.md`.

## Arguments

The user's message may include arguments. In Claude Code, user input arrives via
`$ARGUMENTS`. In other runtimes, extract the equivalent from the user's
conversational message.
