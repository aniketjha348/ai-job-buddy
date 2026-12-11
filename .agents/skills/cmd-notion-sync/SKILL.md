---
name: cmd-notion-sync
description: >
  Publishes a read-only pipeline view to Notion. This is a cross-runtime pointer skill that delegates to
  .claude/commands/notion-sync.md. Triggers on: notion-sync.
context: fork
---

# /notion-sync — Cross-Runtime Pointer

This skill delegates to the canonical `/notion-sync` command specification.

## Execution

1. Read `.claude/commands/notion-sync.md` and follow the workflow defined there.
2. Translate Claude Code tool names using `.agents/TOOL_GLOSSARY.md`.

## Arguments

The user's message may include arguments. In Claude Code, user input arrives via
`$ARGUMENTS`. In other runtimes, extract the equivalent from the user's
conversational message.
