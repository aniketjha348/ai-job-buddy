---
name: cmd-gmail-sync
description: >
  Proposes application status updates from Gmail. This is a cross-runtime pointer skill that delegates to
  .claude/commands/gmail-sync.md. Triggers on: gmail-sync.
context: fork
---

# /gmail-sync — Cross-Runtime Pointer

This skill delegates to the canonical `/gmail-sync` command specification.

## Execution

1. Read `.claude/commands/gmail-sync.md` and follow the workflow defined there.
2. Translate Claude Code tool names using `.agents/TOOL_GLOSSARY.md`.

## Arguments

The user's message may include arguments. In Claude Code, user input arrives via
`$ARGUMENTS`. In other runtimes, extract the equivalent from the user's
conversational message.
