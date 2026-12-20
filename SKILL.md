---
name: kb-flywheel
description: 多AI使用统一提示词可迭代版本 — A closed-loop workflow that unifies prompts and knowledge across multiple AI tools, cuts repeated context, and auto-evolves the KB from each task. Lets an agent read its own knowledge base at task start, prove what it read, and write distilled rules back with a preflight gate, evidence gate, and automatic backup. Use when the user asks for a self-improving knowledge base, wants the agent to learn from each task, distill summaries into rules, keep prompts in sync across AI tools, or mentions preflight, reflect, evidence gate, rule distillation, or context collapse.
agent_created: true
version: 0.1.0
license: MIT
---

# KB Flywheel · 多AI使用统一提示词可迭代版本

## Overview

Give an AI agent a durable memory that actually changes behavior. This skill packages a closed loop:

```
preflight (check → mark → verify)  →  do the task  →  reflect (propose)  →  apply (gated writeback)
```

The agent must prove it read the relevant rules before starting, and a new rule is only written back after it recurs in independent tasks. Nothing is auto-installed; every writeback needs a human confirmation and leaves a backup.

The result: the KB gets sharper over time (a flywheel), instead of a static folder. This counters context collapse (compressing rules until red lines are lost) and one-off tooling.

## When to use

- Building a personal/team knowledge base the agent must actively consult.
- The user wants the agent to learn from every task / auto-distill retrospectives.
- The agent keeps re-making the same mistake and the user wants a rule that sticks.
- Implementing or auditing any self-improving-agent loop with an evidence threshold.

## Core principles

1. One authoritative source. Rules live in files, never in the agent's memory.
2. Prove the read. Reading is logged and verified. If verify fails, do not start.
3. Load on hit only. A trigger table maps keywords → rule files.
4. Distill rules, not transcripts. Only how-to knowledge is promoted.
5. Evidence gate >= 2. A method must recur in >= 2 independent tasks before writeback.
6. Append-only, never rewrite. Always backup + CHANGELOG first.
7. Human confirms. No autonomous commits or pushes.

## Workflow

### Step 1 - Preflight (before the task)

```bash
python scripts/kb_preflight.py check --question "the user's full question"
python scripts/kb_preflight.py mark "<abs path>" "<abs path>"
python scripts/kb_preflight.py verify
```

check parses the trigger table from GLOBAL.md at runtime (no hardcoded keywords), prints the must-read list, and logs a fingerprint. mark records each file actually read. verify fails if a must-read is missing, a sensitive archive was read without a hit, or the KB changed after check. Do not proceed until verify returns PASS.

### Step 2 - Do the task normally

Follow the loaded rules. No special action.

### Step 3 - Reflect (immediately after the task)

```bash
python scripts/kb_reflect.py --task "..." --outcome "..." --method "what I learned"
```

Produces a proposal file; never edits the KB. count < 2 = record only; count >= 2 = writeback allowed but still needs the human's --confirm.

### Step 4 - Apply (only after the human says yes)

```bash
python scripts/kb_apply.py "<proposal.md>" --confirm
```

Refuses if no --confirm / evidence < 2 / wording is placeholder / target missing. On success: backs up target and CHANGELOG, appends the rule to the end of the file, writes CHANGELOG + apply log, prints rollback path.

### Step 5 - Verify the loop

After writeback, run a fake question using the new trigger words. If the new rule file is not in the must-read list, the rule was stored but can never be triggered - a failed loop. Fix the trigger table and re-check.

## Knowledge base layout assumed

```
<kb-root>/
├── AGENTS.md
└── 00-AI提示词中枢/
    ├── GLOBAL.md
    ├── CHANGELOG.md
    └── 分类提示词/C*.md
```

Set KB_ROOT via env var or --kb-root (default ./knowledge-base). The trigger table is read from the 触发词索引 section of GLOBAL.md; editing that table changes routing without touching any script.

## Red lines

- Never put credentials, personal data, case files, or medical records into a KB that syncs remotely. Use a local-only archive with a gate: frontmatter.
- Never auto-push to a remote. Publishing is a human action.
- Never rewrite a whole rule file to make it shorter - delta only.
- If verify fails, stop.

## Resources

- scripts/kb_preflight.py - check / mark / verify
- scripts/kb_reflect.py - proposal + evidence gate
- scripts/kb_apply.py - gated writeback with backup
- scripts/init_kb.py - scaffold a fresh KB
- references/design-principles.md - loop test, progressive disclosure, failure modes
- references/distillation-rules.md - what counts as a rule
- assets/kb-template/ - starter KB files
