# -*- coding: utf-8 -*-
"""Scaffold a fresh knowledge base that this skill can operate on.

  python init_kb.py <target-directory> [--title "My Team KB"]

Creates AGENTS.md, 00-AI提示词中枢/{GLOBAL.md, CHANGELOG.md, 分类提示词/C0-General.md}.
Existing files are never overwritten.
"""
from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

AGENTS = """---
title: AGENTS.md — knowledge base entry for AI agents
type: ai-entry
version: 1.0
updated: {today}
load: read this first, every session
---

# AGENTS.md — read me first

Any AI entering this knowledge base reads this file, then GLOBAL.md, then only the
category files matched by the trigger table. Never execute from memory.

## Load order

1. This file — where you are, what to read.
2. `00-AI提示词中枢/GLOBAL.md` — global rules + the trigger index.
3. Run the preflight: `kb_preflight.py check --question "..."`, read the must-read
   list, then `mark` and `verify`. Do not start until verify returns PASS.
4. Category files in `00-AI提示词中枢/分类提示词/` — only on a keyword hit.

## Hard rules

1. Rules live in files, never in the agent's memory.
2. Reading must be proven (check -> mark -> verify).
3. Sensitive archives (files with a `gate:` frontmatter) are read only on a category hit.
4. Writeback requires an evidence gate and human approval; never auto-push.
"""

GLOBAL = r"""---
title: Global rules
type: global-prompt
version: 1.0
updated: {today}
load: every session
---

# Global rules ({title})

## Core

- Conclusion first. Be concrete. Cite sources for numbers.
- Never execute rules from memory — load the matched file.
- Distill rules, not transcripts. Append-only, never rewrite in place.

## Trigger index

The preflight parses this table at runtime. Add a row to route new keywords to a
rule file — no script edits needed.

| keyword | load |
|---|---|
| security\|auth\|login | `分类提示词/C0-General.md` |
| style\|tone\|format | `分类提示词/C0-General.md` |

## Sensitive archives

Put private files anywhere under the KB root and give them a frontmatter key:

    gate: C1-Finance.md|C2-Legal.md

They are readable only when one of those category files is hit; otherwise the
preflight blocks them and verify FAILs if one was read.
"""

CHANGELOG = """# CHANGELOG

Append-only record of every gated writeback. Managed by kb_apply.py.
"""

CATEGORY = """---
title: General rules
type: category-prompt
version: 1.0
updated: {today}
load: on keyword hit only
trigger: security|auth|login|style|tone|format
---

# General rules

Add concrete, testable rules here. Keep it short; push detail into reference files.
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Scaffold a knowledge base for kb-flywheel")
    parser.add_argument("target", help="Target directory (created if missing)")
    parser.add_argument("--title", default="My KB")
    args = parser.parse_args()

    root = Path(args.target).expanduser().resolve()
    hub = root / "00-AI提示词中枢"
    cat = hub / "分类提示词"
    for d in (root, hub, cat):
        d.mkdir(parents=True, exist_ok=True)

    files = {
        root / "AGENTS.md": AGENTS.format(today=date.today().isoformat()),
        hub / "GLOBAL.md": GLOBAL.format(today=date.today().isoformat(), title=args.title),
        hub / "CHANGELOG.md": CHANGELOG,
        cat / "C0-General.md": CATEGORY.format(today=date.today().isoformat()),
    }
    for path, content in files.items():
        if path.exists():
            print("SKIP (exists): " + str(path))
            continue
        path.write_text(content, encoding="utf-8")
        print("CREATED: " + str(path))

    print("\nNext: set KB_ROOT=" + str(root))
    print("Then: python kb_preflight.py check --question \"your question\"")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
