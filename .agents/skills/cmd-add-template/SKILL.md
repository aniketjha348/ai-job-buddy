---
name: cmd-add-template
description: >
  Registers a custom CV or cover letter template. This is a cross-runtime pointer skill that delegates to
  .claude/commands/add-template.md. Triggers on: add-template.
context: fork
---

# /add-template — Cross-Runtime Pointer

This skill delegates to the canonical `/add-template` command specification.

## Execution

1. Read `.claude/commands/add-template.md` and follow the workflow defined there.
2. Translate Claude Code tool names using `.agents/TOOL_GLOSSARY.md`.

## Arguments

The user's message may include arguments. In Claude Code, user input arrives via
`$ARGUMENTS`. In other runtimes, extract the equivalent from the user's
conversational message.
