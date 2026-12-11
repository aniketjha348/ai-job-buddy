---
name: cmd-expand
description: >
  Adds competencies found in public profiles and course syllabi. This is a cross-runtime pointer skill that delegates to
  .claude/commands/expand.md. Triggers on: expand.
context: fork
---

# /expand — Cross-Runtime Pointer

This skill delegates to the canonical `/expand` command specification.

## Execution

1. Read `.claude/commands/expand.md` and follow the workflow defined there.
2. Translate Claude Code tool names using `.agents/TOOL_GLOSSARY.md`.

## Arguments

The user's message may include arguments. In Claude Code, user input arrives via
`$ARGUMENTS`. In other runtimes, extract the equivalent from the user's
conversational message.
