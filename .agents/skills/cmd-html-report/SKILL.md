---
name: cmd-html-report
description: >
  Generates an offline dashboard of applications. This is a cross-runtime pointer skill that delegates to
  .claude/commands/html-report.md. Triggers on: html-report.
context: fork
---

# /html-report — Cross-Runtime Pointer

This skill delegates to the canonical `/html-report` command specification.

## Execution

1. Read `.claude/commands/html-report.md` and follow the workflow defined there.
2. Translate Claude Code tool names using `.agents/TOOL_GLOSSARY.md`.

## Arguments

The user's message may include arguments. In Claude Code, user input arrives via
`$ARGUMENTS`. In other runtimes, extract the equivalent from the user's
conversational message.
