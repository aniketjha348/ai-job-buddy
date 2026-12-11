---
name: cmd-outreach
description: >
  Drafts and sends tailored outreach emails with your tailored resume PDF attached using Gmail SMTP and an App Password.
  This is a cross-runtime pointer skill that delegates to .claude/commands/outreach.md. Triggers on: outreach.
context: fork
---

# /outreach — Cross-Runtime Pointer

This skill delegates to the canonical `/outreach` command specification.

## Execution

1. Read `.claude/commands/outreach.md` and follow the workflow defined there.
2. Translate Claude Code tool names using `.agents/TOOL_GLOSSARY.md`.

## Arguments

The user's message may include arguments. In Claude Code, user input arrives via
`$ARGUMENTS`. In other runtimes, extract the equivalent from the user's
conversational message.
