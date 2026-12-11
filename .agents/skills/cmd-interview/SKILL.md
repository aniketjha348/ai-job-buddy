---
name: cmd-interview
description: >
  Builds a stage-specific interview prep pack and runs a mock interview. This is a cross-runtime pointer skill that delegates to
  .claude/commands/interview.md. Triggers on: interview.
context: fork
---

# /interview — Cross-Runtime Pointer

This skill delegates to the canonical `/interview` command specification.

## Execution

1. Read `.claude/commands/interview.md` and follow the workflow defined there.
2. Translate Claude Code tool names using `.agents/TOOL_GLOSSARY.md`.

## Arguments

The user's message may include arguments. In Claude Code, user input arrives via
`$ARGUMENTS`. In other runtimes, extract the equivalent from the user's
conversational message.
