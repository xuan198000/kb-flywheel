# -*- coding: utf-8 -*-
"""Reflect right after a task: produce a proposal, never auto-edit the KB.

Hard constraints (anti context-collapse):
  1. delta append / merge dupes / drop stale only; never rewrite whole files.
  2. evidence gate: a method must recur in >= 2 independent tasks before writeback.
  3. append to end of file only, never insert mid-body (protects line-number indexes).
  4. backup + CHANGELOG before writeback (done by kb_apply.py).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

EVIDENCE_THRESHOLD = 2


def resolve_kb_root(cli_value: str | None) -> Path:
    raw = cli_value or os.environ.get("KB_ROOT") or "./knowledge-base"
    return Path(raw).expanduser().resolve()


def now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def append_jsonl(path: Path, record: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False) + "\n")


def read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    return out


def knowledge_files(kb_root: Path) -> list[Path]:
    hub = kb_root / "00-AI提示词中枢"
    files = [kb_root / "AGENTS.md", hub / "GLOBAL.md"]
    files.extend(sorted((hub / "分类提示词").glob("C*.md")))
    return [p for p in files if p.exists()]


def coverage(method: str, kb_root: Path) -> list[dict]:
    """Only count a file as strongly covered if >= half the word-blocks hit."""
    terms = [t for t in re.findall(r"[\u4e00-\u9fa5A-Za-z0-9]{3,8}", method)]
    out = []
    for path in knowledge_files(kb_root):
        text = path.read_text(encoding="utf-8", errors="ignore")
        hit = sorted({t for t in terms if t in text})
        if hit and len(hit) >= max(1, len(terms) // 2):
            out.append({"file": path.name, "terms": hit})
    return out


def build(args: argparse.Namespace, kb_root: Path, ops: Path) -> tuple[Path, dict]:
    ts = now()
    key = hashlib.sha256(args.method.encode("utf-8")).hexdigest()[:12]
    proposals = ops / "proposals"
    logs = ops / "logs"
    evidence_log = logs / "evidence.jsonl"
    reflect_log = logs / "reflect.jsonl"
    proposals.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y-%m-%d-%H%M%S")
    proposal_path = proposals / f"{stamp}-{key}.md"

    evidence = [r for r in read_jsonl(evidence_log) if r.get("method_key") == key]
    count = len(evidence) + 1
    append_jsonl(evidence_log, {"ts": ts, "kind": "evidence", "method_key": key,
                                "method": args.method, "task": args.task[:200]})
    allowed = count >= EVIDENCE_THRESHOLD
    cov = coverage(args.method, kb_root)
    target = args.target or "GLOBAL.md"
    wording = args.wording.strip() or "(TODO: add a <=60-char delta rule stating what to do / when)"

    lines = [
        f"# Retrospective proposal · {ts}", "",
        f"- Evidence gate: occurrence {count}/{EVIDENCE_THRESHOLD} -> " + ("WRITEBACK ALLOWED" if allowed else "RECORD ONLY, writeback blocked"),
        f"- Target: `{target}` (append to end, never insert mid-body)", "",
        "## Task", args.task, "",
        "## Outcome", args.outcome, "",
        "## New method / what was learned", args.method, "",
        "## Existing KB coverage",
    ]
    if cov:
        for item in cov:
            lines.append(f"- `{item['file']}` already contains: {', '.join(item['terms'][:8])}")
        lines.append("-> Prefer merging into existing entries; avoid duplicate stacking.")
    else:
        lines.append("- No existing file covers this -> candidate new rule.")
    lines += [
        "", "## Distillation constraints (hard)",
        "1. delta append / merge dupes / drop stale only; NEVER rewrite whole files.",
        "2. Fewer words, more meaning: merge repeats, drop stale rules, never touch red lines.",
        "3. Numbers, laws, amounts: verify from two sources; real evidence beats search.",
        "", "## Content to append", "```text", wording, "```", "",
        "## Gate and next step",
        "- Status: awaiting human approval. apply.py refuses before confirmation.",
        f"- After approval: `python kb_apply.py \"{proposal_path}\" --confirm`",
        "- apply backs up to `backups/<timestamp>/`, appends, updates frontmatter, writes CHANGELOG.",
        "- Rollback: copy the file back from the matching backups directory.", "",
        "## Falsifiable check",
        "- After 20 tasks: preflight hit rate 100%, GLOBAL.md length flat or shrinking, zero red-line-missed incidents; any failure -> rollback.",
    ]
    proposal_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    append_jsonl(reflect_log, {"ts": ts, "kind": "reflect", "task": args.task[:200],
                               "method": args.method, "method_key": key,
                               "evidence_count": count, "proposal": str(proposal_path),
                               "allowed": allowed})
    return proposal_path, {"count": count, "allowed": allowed, "coverage": cov, "key": key}


def main() -> int:
    parser = argparse.ArgumentParser(description="Post-task retrospective proposal (never auto-edits KB)")
    parser.add_argument("--task", required=True)
    parser.add_argument("--outcome", required=True)
    parser.add_argument("--method", required=True)
    parser.add_argument("--wording", default="")
    parser.add_argument("--target", default="GLOBAL.md")
    parser.add_argument("--kb-root", default=None)
    args = parser.parse_args()

    kb_root = resolve_kb_root(args.kb_root)
    ops = kb_root / ".kb-ops"
    path, meta = build(args, kb_root, ops)
    print("[reflect] proposal: " + str(path))
    print(f"evidence gate: {meta['count']}/{EVIDENCE_THRESHOLD} -> " + ("writeback allowed" if meta["allowed"] else "record only"))
    print("existing KB coverage: " + (", ".join(c["file"] for c in meta["coverage"]) or "none"))
    print("No KB file was modified. Apply only after human approval.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
