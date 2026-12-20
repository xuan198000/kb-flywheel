# -*- coding: utf-8 -*-
"""Gated writeback: only after human approval, with backup + CHANGELOG + append-only.

  python kb_apply.py "<proposal.md>" --confirm

Refuses when: no --confirm / evidence count < 2 / wording still placeholder / target missing.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

EVIDENCE_THRESHOLD = 2


def resolve_kb_root(cli_value: str | None) -> Path:
    raw = cli_value or os.environ.get("KB_ROOT") or "./knowledge-base"
    return Path(raw).expanduser().resolve()


def parse_proposal(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    count_m = re.search(r"occurrence\s+(\d+)\s*/\s*\d+", text)
    target_m = re.search(r"Target:\s*`([^`]+)`", text)
    wording_m = re.search(r"## Content to append\s*```text\s*(.*?)\s*```", text, flags=re.DOTALL)
    task_m = re.search(r"## Task\s*(.+?)\s*##", text, flags=re.DOTALL)
    return {"count": int(count_m.group(1)) if count_m else 0,
            "target": target_m.group(1).strip() if target_m else "",
            "wording": wording_m.group(1).strip() if wording_m else "",
            "task": task_m.group(1).strip()[:120] if task_m else ""}


def main() -> int:
    parser = argparse.ArgumentParser(description="Gated rule writeback to the knowledge base")
    parser.add_argument("proposal")
    parser.add_argument("--confirm", action="store_true")
    parser.add_argument("--kb-root", default=None)
    args = parser.parse_args()

    kb_root = resolve_kb_root(args.kb_root)
    hub = kb_root / "00-AI提示词中枢"
    changelog = hub / "CHANGELOG.md"
    ops = kb_root / ".kb-ops"
    backups = ops / "backups"
    apply_log = ops / "logs" / "apply.jsonl"

    proposal = Path(args.proposal)
    if not proposal.exists():
        print("[apply] FAIL proposal not found")
        return 2
    data = parse_proposal(proposal)
    if not args.confirm:
        print("[apply] refused: requires --confirm after human approval")
        return 2
    if data["count"] < EVIDENCE_THRESHOLD:
        print(f"[apply] refused: evidence {data['count']} < {EVIDENCE_THRESHOLD}, record only")
        return 2
    if not data["wording"] or "TODO" in data["wording"]:
        print("[apply] refused: wording is still a placeholder")
        return 2
    target = kb_root / data["target"] if data["target"] == "AGENTS.md" else hub / data["target"]
    if not target.exists():
        print("[apply] FAIL target not found: " + str(target))
        return 2
    if not changelog.exists():
        print("[apply] FAIL CHANGELOG not found: " + str(changelog))
        return 2

    ts = datetime.now().strftime("%Y-%m-%d-%H%M%S")
    backup_dir = backups / ts
    backup_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(target, backup_dir / target.name)
    shutil.copy2(changelog, backup_dir / changelog.name)

    original = target.read_text(encoding="utf-8")
    updated = original
    if target.name == "GLOBAL.md":
        updated = re.sub(r"^updated:\s*.+$", "updated: " + datetime.now().strftime("%Y-%m-%d"), updated, count=1, flags=re.MULTILINE)
        version_m = re.search(r"^version:\s*([\d.]+)\s*$", updated, flags=re.MULTILINE)
        if version_m:
            parts = version_m.group(1).split(".")
            parts[-1] = str(int(parts[-1]) + 1)
            updated = re.sub(r"^version:\s*[\d.]+\s*$", "version: " + ".".join(parts), updated, count=1, flags=re.MULTILINE)
    target.write_text(updated.rstrip("\n") + "\n\n" + data["wording"].strip() + "\n", encoding="utf-8")

    entry = ["", f"## {ts} · gated writeback (human approved)", "",
             f"- proposal: `{proposal}`",
             f"- target: `{target.name}`, appended to end, no mid-body insert",
             f"- evidence: occurrence {data['count']}",
             f"- backup: `{backup_dir}`",
             f"- appended: {data['wording'][:200]}", ""]
    with changelog.open("a", encoding="utf-8") as handle:
        handle.write("\n".join(entry))

    apply_log.parent.mkdir(parents=True, exist_ok=True)
    with apply_log.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps({"ts": datetime.now().isoformat(timespec="seconds"),
                                 "proposal": str(proposal), "target": str(target),
                                 "evidence_count": data["count"], "backup": str(backup_dir),
                                 "task": data["task"]}, ensure_ascii=False) + "\n")
    print("[apply] done: " + str(target))
    print("[apply] backup: " + str(backup_dir))
    print("[apply] CHANGELOG appended; rollback: copy from the backup directory")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
