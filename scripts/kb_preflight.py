# -*- coding: utf-8 -*-
"""Preflight: prove the agent read the rules before starting a task.

check --question  parse trigger table, print must-read list, log fingerprint
mark <path> ...  record each file actually read (hash + timestamp)
verify           fail if must-read missing / sensitive archive leaked / KB changed

The trigger table is parsed at runtime from GLOBAL.md, never hardcoded.
Configure KB_ROOT via env var or --kb-root (default: ./knowledge-base).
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


def resolve_kb_root(cli_value: str | None) -> Path:
    raw = cli_value or os.environ.get("KB_ROOT") or "./knowledge-base"
    return Path(raw).expanduser().resolve()


def norm(path: str | Path) -> str:
    return os.path.normcase(os.path.normpath(str(Path(path))))


def now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def file_state(path: Path) -> dict:
    if not path.exists():
        return {"path": str(path), "exists": False, "mtime": "", "sha12": ""}
    stat = path.stat()
    digest = hashlib.sha256(path.read_bytes()).hexdigest()[:12]
    return {"path": str(path), "exists": True,
            "mtime": datetime.fromtimestamp(stat.st_mtime).isoformat(timespec="seconds"),
            "sha12": digest}


def append_jsonl(path: Path, record: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False) + "\n")


def read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return out


def frontmatter_value(text: str, key: str) -> str:
    match = re.search(rf"^{key}:\s*(.+)$", text, flags=re.MULTILINE)
    return match.group(1).strip() if match else ""


def parse_triggers(global_text: str, category_dir: Path) -> list[dict]:
    """Parse the keyword table: keyword cell -> category file. Supports both
the Chinese header 触发词索引 and an English 'Trigger index' header."""
    rows: list[dict] = []
    in_table = False
    for line in global_text.splitlines():
        if "触发词索引" in line or "trigger index" in line.lower():
            in_table = True
            continue
        if not in_table:
            continue
        parts = re.split(r"(?<!\\)\|", line.strip())
        if len(parts) < 3:
            continue
        word_cell, load_cell = parts[1].strip(), parts[2].strip()
        if word_cell.startswith("-") or word_cell in ("命中词", "加载", "keyword", "load"):
            continue
        file_match = re.search(r"(?:分类提示词/|category/)?([^`\s]+\.md)", load_cell)
        if not file_match:
            continue
        words = [w.strip() for w in word_cell.replace("\\|", "|").split("|") if w.strip()]
        rows.append({"words": words, "file": category_dir / file_match.group(1)})
    return rows


def discover_archives(kb_root: Path) -> list[dict]:
    """Any .md with a `gate:` frontmatter key is a sensitive archive: readable only
    when one of its gate categories was hit. This keeps the mechanism generic."""
    archives = []
    for path in sorted(kb_root.rglob("*.md")):
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        gate_raw = frontmatter_value(text, "gate")
        if not gate_raw:
            continue
        gates = {g.strip() for g in gate_raw.strip("[]").split("|") if g.strip()}
        archives.append({"path": path, "label": path.stem, "gate": gates})
    return archives


def cmd_check(question: str, kb_root: Path, ops: Path) -> int:
    agents = kb_root / "AGENTS.md"
    hub = kb_root / "00-AI提示词中枢"
    global_file = hub / "GLOBAL.md"
    category_dir = hub / "分类提示词"
    logs = ops / "logs"
    preflight_log = logs / "preflight.jsonl"
    reads_log = logs / "reads.jsonl"

    missing = [p for p in (agents, global_file) if not p.exists()]
    if missing:
        print("[preflight] FAIL missing authoritative source: " + ", ".join(str(p) for p in missing))
        return 2

    agents_text = agents.read_text(encoding="utf-8")
    global_text = global_file.read_text(encoding="utf-8")
    rows = parse_triggers(global_text, category_dir)
    merged: dict[str, dict] = {}
    for row in rows:
        matched = [w for w in row["words"] if w and w in question]
        if not matched:
            continue
        key = str(row["file"])
        if key in merged:
            for w in matched:
                if w not in merged[key]["words"]:
                    merged[key]["words"].append(w)
        else:
            merged[key] = {"file": key, "exists": row["file"].exists(), "words": matched}
    hits = list(merged.values())

    required = [str(agents), str(global_file)]
    hit_names = {Path(h["file"]).name for h in hits}
    archives = discover_archives(kb_root)
    archives_allowed = [str(a["path"]) for a in archives if hit_names & a["gate"]]
    archives_blocked = [str(a["path"]) for a in archives if not (hit_names & a["gate"])]
    must_read = required + [h["file"] for h in hits] + archives_allowed

    record = {"ts": now(), "kind": "preflight", "kb_root": str(kb_root),
              "question_chars": len(question),
              "question_sha12": hashlib.sha256(question.encode("utf-8")).hexdigest()[:12],
              "question_preview": question[:100],
              "global_version": frontmatter_value(global_text, "version"),
              "global_state": file_state(global_file), "agents_state": file_state(agents),
              "trigger_rows": len(rows), "required": required, "hits": hits,
              "must_read": must_read, "archives_allowed": archives_allowed,
              "archives_blocked": archives_blocked}
    append_jsonl(preflight_log, record)

    print("[preflight] " + record["ts"])
    print("KB root: " + str(kb_root))
    print(f"authoritative: AGENTS.md({record['agents_state']['mtime']}) / GLOBAL.md v{record['global_version']}({record['global_state']['mtime']})")
    print(f"trigger table: {len(rows)} rows, parsed live from GLOBAL.md")
    print(f"must-read {len(required)}:")
    for path in required:
        print("  - " + path)
    print(f"category hits {len(hits)}:")
    if not hits:
        print("  (none - only the must-read list this time)")
    for hit in hits:
        flag = "" if hit["exists"] else " [FILE MISSING!]"
        print(f"  - {Path(hit['file']).name}  hit: {', '.join(hit['words'])}{flag}")
    print("sensitive archives (hit-gated only):")
    for a in archives:
        path = str(a["path"])
        if path in archives_allowed:
            print(f"  [ALLOW] {a['label']}: {Path(path).name} (hit {', '.join(sorted(a['gate']))})")
        else:
            print(f"  [BLOCK] {a['label']}: {Path(path).name} (no hit, do not read)")
    print(f"total must-read: {len(must_read)}")
    print("then run:")
    print("  python kb_preflight.py mark " + " ".join('"' + p + '"' for p in must_read))
    print("  python kb_preflight.py verify")
    return 0


def cmd_mark(paths: list[str], ops: Path) -> int:
    reads_log = ops / "logs" / "reads.jsonl"
    for raw in paths:
        path = Path(raw)
        state = file_state(path)
        append_jsonl(reads_log, {"ts": now(), "kind": "read", **state})
        print(("OK   " if state["exists"] else "MISS ") + str(path))
    return 0


def cmd_verify(kb_root: Path, ops: Path) -> int:
    logs = ops / "logs"
    preflight_log = logs / "preflight.jsonl"
    reads_log = logs / "reads.jsonl"
    global_file = kb_root / "00-AI提示词中枢" / "GLOBAL.md"

    flights = [r for r in read_jsonl(preflight_log) if r.get("kind") == "preflight"]
    if not flights:
        print("[verify] FAIL no preflight record; run check first")
        return 2
    last = flights[-1]
    since = last["ts"]
    reads = {norm(r["path"]) for r in read_jsonl(reads_log)
             if r.get("kind") == "read" and r.get("ts", "") >= since and r.get("exists")}
    missing = [p for p in last["must_read"] if norm(p) not in reads]
    changed = file_state(global_file)["sha12"] != last["global_state"]["sha12"]
    print("[verify] preflight " + last["ts"] + f" · fingerprint {last['question_sha12']}")
    print(f"must-read {len(last['must_read'])} / verified {len(last['must_read']) - len(missing)}")
    for path in last["must_read"]:
        print(("  [read] " if path not in missing else "  [MISSING] ") + path)
    print("KB changed after check: " + ("YES -> rerun check" if changed else "no"))
    blocked = last.get("archives_blocked", [])
    leaked = [p for p in blocked if norm(p) in reads]
    print("blocked archives: " + (", ".join(Path(p).name for p in blocked) or "none")
          + (" -> LEAKED: " + ", ".join(Path(p).name for p in leaked) if leaked else " -> not read OK"))
    if missing:
        print("[verify] FAIL missing reads: " + ", ".join(Path(p).name for p in missing))
        return 1
    if leaked:
        print("[verify] FAIL sensitive archive read without a category hit")
        return 1
    if changed:
        print("[verify] FAIL KB changed after check; rerun check")
        return 1
    print("[verify] PASS")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Preflight: prove the agent read the rules")
    parser.add_argument("--kb-root", default=None, help="Knowledge base root (overrides KB_ROOT env)")
    sub = parser.add_subparsers(dest="cmd", required=True)
    p_check = sub.add_parser("check")
    p_check.add_argument("--question", default="")
    p_check.add_argument("--question-file", default="")
    p_mark = sub.add_parser("mark")
    p_mark.add_argument("paths", nargs="+")
    sub.add_parser("verify")

    args = parser.parse_args()
    kb_root = resolve_kb_root(args.kb_root)
    ops = kb_root / ".kb-ops"

    if args.cmd == "check":
        question = args.question
        if args.question_file:
            question = Path(args.question_file).read_text(encoding="utf-8")
        if not question.strip():
            question = sys.stdin.read()
        return cmd_check(question.strip(), kb_root, ops)
    if args.cmd == "mark":
        return cmd_mark(args.paths, ops)
    return cmd_verify(kb_root, ops)


if __name__ == "__main__":
    raise SystemExit(main())
