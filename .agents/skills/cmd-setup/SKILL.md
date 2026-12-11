---
name: cmd-setup
description: >
  Runs onboarding setup to collect candidate professional details and build profile files. This is a cross-runtime pointer skill that delegates to
  .claude/commands/setup.md. Triggers on: setup.
context: fork
---

# /setup — Cross-Runtime Pointer

This skill delegates to the canonical `/setup` command specification.

## Execution

1. Read `.claude/commands/setup.md` and follow the workflow defined there.
2. Translate Claude Code tool names using `.agents/TOOL_GLOSSARY.md`.

## Arguments

The user's message may include arguments. In Claude Code, user input arrives via
`$ARGUMENTS`. In other runtimes, extract the equivalent from the user's
conversational message.
