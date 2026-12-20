---
title: Global rules
type: global-prompt
version: 1.0
updated: 2026-12-20
load: every session
---

# Global rules

## Trigger index

The preflight parses this table at runtime. Add rows to route keywords to rule files.

| 命中词 | load |
|---|---|
| 安全\|登录\|鉴权 | `分类提示词/C0-General.md` |
| 风格\|语气\|格式 | `分类提示词/C0-General.md` |

## Core rules

- Conclusion first. Cite sources for numbers.
- Rules live in files, never in memory.
- Distill rules, not transcripts. Append-only.
