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

The agent must **prove** it read the relevant rules before starting `verify`, and a new rule is only written back after it recurs in independent tasks. Nothing is auto-installed into the knowledge base; every writeback needs a human confirmation and leaves a backup.

The result: the knowledge base gets sharper over time (a flywheel), instead of being a static folder the agent ignores. This directly counters two failure modes — **context collapse** (compressing rules until red lines are lost) and **one-off tooling** (a system that learns nothing from its own output).

## When to use

- Building a personal/team knowledge base the agent must actively consult, not just store.
- The user says "make the agent learn from every task", "auto-distill our retrospectives", "keep our prompts evolving".
- The agent keeps re-making the same mistake and the user wants a rule that sticks.
- Implementing or auditing any self-improving-agent loop with an evidence threshold.

## Core principles (read `references/design-principles.md` for the full rationale)

1. **One authoritative source.** Rules live in files, never in the agent's memory. The agent never executes from recall.
2. **Prove the read.** Reading is not enough — it is logged and verified. If `verify` fails, do not start.
3. **Load on hit only.** A trigger table maps keywords → rule files; load only what matches, to protect context.
4. **Distill rules, not transcripts.** Only "how to do it" knowledge is promoted. Logs, case material, and news are not rules (see `references/distillation-rules.md`).
5. **Evidence gate >= 2.** A method must recur in >= 2 independent tasks before it may be written back.
6. **Append-only, never rewrite.** Writeback appends to the end of a file, never inserts mid-body (protects line-number indexes). Always backup + CHANGELOG first.
7. **Human confirms.** The agent prepares proposals; the human points and executes the writeback. No autonomous commits or pushes.

## Workflow

### Step 1 — Preflight (before the task)

```bash
python scripts/kb_preflight.py check --question "the user's full question"
python scripts/kb_preflight.py mark "/absolute/path/A.md" "/absolute/path/B.md"
python scripts/kb_preflight.py verify
```

- `check` parses the trigger table from `GLOBAL.md` at runtime (no hardcoded keywords), prints the must-read list, and logs the question fingerprint.
- `mark` records each file actually read (path + hash + timestamp).
- `verify` fails if any must-read file is missing, if sensitive archives were read without a hit, or if the KB changed after `check`.
- **Do not proceed until verify returns PASS.**

### Step 2 — Do the task normally

Follow the loaded rules. No special action.

### Step 3 — Reflect (immediately after the task, same session)

```bash
python scripts/kb_reflect.py \
  --task "what was done" \
  --outcome "the deliverable" \
  --method "the new technique or rule learned" \
  [--wording "the <=60-char rule to append"] \
  [--target GLOBAL.md]
```

Produces a proposal file. It never edits the knowledge base. The evidence counter is keyed by the method text; read the printed count:
- count < 2 → **record only**, writeback is blocked.
- count >= 2 → writeback is allowed, but still requires the human's `--confirm`.

### Step 4 — Apply (only after the human says yes)

```bash
python scripts/kb_apply.py "proposals/2026-12-20-101806-abc123.md" --confirm
```

Refuses to run if: no `--confirm`, evidence count < 2, the appended wording is still a placeholder, or the target file is missing. On success it:
1. Backs up the target file and CHANGELOG to a timestamped `backups/` folder.
2. Appends the rule to the **end** of the target file (bumps version + updated date if it is `GLOBAL.md`).
3. Writes a CHANGELOG entry and an apply log.
4. Prints the rollback path.

### Step 5 — Verify the loop (closing the loop)

After writeback, run a fake question that should hit the new rule:

```bash
python scripts/kb_preflight.py check --question "a question using the new trigger words"
```

If the new rule file is not in the must-read list, the rule was stored but can never be triggered — that is a failed loop. Fix the trigger table and re-check.

## Knowledge base layout assumed by the scripts

```
knowledge-base/                     # the KB_ROOT directory
├── AGENTS.md                       # AI entry: load order + file responsibilities
└── 00-AI提示词中枢/
    ├── GLOBAL.md                   # global rules + "触发词索引" table
    ├── 分类提示词/C*.md            # category rule files (loaded on hit)
    └── CHANGELOG.md
```

Set `KB_ROOT` via environment variable or `--kb-root` (default `./knowledge-base`). The trigger table is read from the `触发词索引` section of `GLOBAL.md`; editing that table changes the routing without touching any script.

## Red lines

- Never put credentials, personal data, case files, or medical records into a knowledge base that syncs to a remote. Keep them in a separate local-only archive with a `gate:` frontmatter; the preflight blocks reading it unless a category hit allows it.
- Never auto-push to a remote. Publishing is a human action.
- Never rewrite a whole rule file to "make it shorter" — delta only.
- If `verify` fails, stop. Do not rationalize proceeding.

## Resources

- `scripts/kb_preflight.py` — check / mark / verify with fingerprint + hash + leak detection.
- `scripts/kb_reflect.py` — proposal generation + evidence gate counter.
- `scripts/kb_apply.py` — gated writeback with backup, append-only, CHANGELOG.
- `scripts/init_kb.py` — scaffold a fresh knowledge base with the layout above.
- `references/design-principles.md` — the six-question loop test, progressive disclosure, failure modes.
- `references/distillation-rules.md` — what counts as a rule vs. a transcript.
- `assets/kb-template/` — starter AGENTS.md / GLOBAL.md / category file templates.
