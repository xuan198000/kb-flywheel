# Distillation rules — what becomes a rule

The single most important judgment in a self-evolving KB: promote **how-to rules**, not a record of what happened. Getting this wrong turns the KB into a junk drawer.

## Promote (yes)

- A reusable method: "when X, do Y, because Z" that would change a future action.
- A red line or boundary: "never do X because it breaks Y."
- A trigger word that should route to an existing rule file.
- A correction of a wrong rule, stated as a delta (append the fix, mark the old line stale).
- A verification step that caught a real error.

## Do not promote (no)

- Transcripts, summaries of a single task, or "today I did X."
- News, case material, customer data, or anything with a person's name/ID/medical record.
- One-off facts that will not recur.
- Vague aspirations ("be better at Y") with no testable behavior.
- Numbers without a source and a verification date.

## The test

Before writing a candidate rule, ask:

1. Would this change what the agent does on a *different, future* task? If no, drop it.
2. Is it stated as "do X when Y" (testable) rather than "remember Z"? If no, rewrite.
3. Has the same method appeared in >= 2 independent tasks? If no, it stays in the evidence log as record-only.
4. Does an existing file already cover it? If yes, merge/append a delta instead of creating a duplicate entry.

## Wording format

Keep appended rules to ~60 characters where possible. Pattern:

```
[trigger/condition] -> [action] ; why: [one-line reason]
```

Example (Chinese):

```
出法律文书前 -> 先读 CLAUDE.md 第十一节；why: 不在默认目录，不读必然格式报废
```

## Red lines for distillation

- Never rewrite a whole file to shorten it (that is how red lines disappear).
- Append to the end only — never insert mid-body; line-number indexes depend on it.
- Mark stale rules as `deprecated` in place; do not delete the evidence.
- Keep personal/sensitive data out of any file that syncs to a remote.
