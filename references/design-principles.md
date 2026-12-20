# Design principles

Why this skill is built this way, and how to tell if it is actually working.

## The closed loop (six questions)

A knowledge base is only a "system" if the second run differs from the first. Before shipping any change, answer these six:

1. **Where does data come from?** Captured as a byproduct of work, not manual discipline. Here: `reflect.py` triggers right after each task.
2. **Is there a return port?** The most commonly missing link. Here: proposal -> evidence gate -> apply puts results back into the KB.
3. **Does state change?** Yes: evidence counters, version numbers, CHANGELOG, rule files.
4. **Does the next run change because of the last?** Yes: a promoted rule enters the trigger table, so the next preflight loads it. If not, the loop is broken.
5. **Why come back tomorrow?** The KB gets measurably sharper; the agent stops repeating known mistakes.
6. **Is data accumulating?** Yes: every reflect event is logged; rules are distilled and merged, not discarded.

**Test:** run the loop twice. If the second cycle's input is identical to the first, there is no closed loop — fix it before shipping.

## Two fake systems to avoid

- **Output-only**: reports, checklists, template libraries that never take anything back.
- **Read-only**: a "knowledge base" that is displayed but never changed by use.

## Progressive disclosure (three levels)

| Level | Content | When loaded | Budget |
|---|---|---|---|
| 1 | name + description in frontmatter | always, at agent startup | ~100 tokens |
| 2 | SKILL.md body | when the skill triggers | <5k tokens / <500 lines |
| 3 | scripts/, references/, assets/ | on demand | unlimited (scripts run without entering context) |

Keep SKILL.md as a navigation hub. Push detail into references/. Keep references one level deep from SKILL.md. Use forward slashes in all paths. Scripts run as code — only their output enters context.

## Degrees of freedom

| Scenario | Freedom | Style |
|---|---|---|
| Creative / analysis | high | goal-oriented, let the agent decide |
| Format / data processing | medium | provide a framework, allow latitude |
| Critical / brittle operations | low | exact steps, mandatory verification |

Preflight and writeback are **low freedom**. Distillation wording is **medium freedom**.

## Failure modes this design guards against

- **Context collapse**: aggressive shortening deletes red lines. Guard: delta-only edits, never rewrite whole files.
- **One-off tooling**: a system that learns nothing from its output. Guard: the six-question loop test and the fake-question verification.
- **Rule pollution**: a single lucky attempt promoted as a rule. Guard: evidence gate >= 2 + human confirmation.
- **Trigger miss**: a rule is stored but can never be loaded. Guard: after writeback, run a fake question using the new trigger words and confirm preflight lists the file.
- **Sensitive leak**: private archives pulled into a synced KB. Guard: `gate:` frontmatter + preflight leak detection.

## Retention formula

visible progress + achievement markers + user autonomy + low friction. The KB should show what changed (CHANGELOG, evidence counts), let the user choose what to promote, and make capture a byproduct of normal work.
