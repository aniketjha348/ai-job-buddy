---
name: cmd-outcome
description: >
  Records application results, archives materials, drafts follow-ups. This is a cross-runtime pointer skill that delegates to
  .claude/commands/outcome.md. Triggers on: outcome.
context: fork
---

# /outcome — Cross-Runtime Pointer

This skill delegates to the canonical `/outcome` command specification.

## Execution

1. Read `.claude/commands/outcome.md` and follow the workflow defined there.
2. Translate Claude Code tool names using `.agents/TOOL_GLOSSARY.md`.

## Arguments

The user's message may include arguments. In Claude Code, user input arrives via
`$ARGUMENTS`. In other runtimes, extract the equivalent from the user's
conversational message.
