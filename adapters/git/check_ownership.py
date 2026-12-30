#!/usr/bin/env python3
"""MACAW Git Adapter — Task Contract `allowed_paths` ownership & conflict checker.

Zero third-party dependencies. Usable locally or inside GitHub Actions so
isolated agents (e.g., Freebuff and Antigravity) cannot silently edit the same
paths in parallel on the same repository.

Examples:
    python3 adapters/git/check_ownership.py
    python3 adapters/git/check_ownership.py --task-id task_xyz --git-diff-base origin/main
    python3 adapters/git/check_ownership.py --task-id task_xyz --changed-files core/a.go docs/b.md
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

ACTIVE_STATES = {"ACCEPTED", "IN_PROGRESS"}
VALID_STATES = {
    "PROPOSED",
    "REVIEWED",
    "ACCEPTED",
    "IN_PROGRESS",
    "BLOCKED",
    "COMPLETED",
    "INTEGRATED",
    "REJECTED",
    "CANCELLED",
}


def normalize_path(p: str) -> str:
    p = p.replace("\\", "/").strip()
    while p.startswith("./"):
        p = p[2:]
    return p.strip("/")


def glob_to_regex(pattern: str) -> re.Pattern[str]:
    pat = normalize_path(pattern)
    if pat.endswith("/**"):
        prefix = re.escape(pat[:-3])
        return re.compile(rf"^{prefix}(/.*)?$")
    out = []
    i = 0
    while i < len(pat):
        ch = pat[i]
        if pat[i : i + 2] == "**":
            out.append(".*")
            i += 2
        elif ch == "*":
            out.append("[^/]*")
            i += 1
        elif ch == "?":
            out.append("[^/]")
            i += 1
        else:
            out.append(re.escape(ch))
            i += 1
    return re.compile("^" + "".join(out) + "$")


def path_matches(path: str, pattern: str) -> bool:
    return bool(glob_to_regex(pattern).match(normalize_path(path)))


def static_prefix(pattern: str) -> str:
    pat = normalize_path(pattern)
    out = []
    for ch in pat:
        if ch in "*?[":
            break
        out.append(ch)
    return "".join(out)


def patterns_overlap(a: str, b: str) -> bool:
    """Conservative overlap check for two POSIX glob patterns."""
    na, nb = normalize_path(a), normalize_path(b)
    if na == nb:
        return True
    if path_matches(na, nb) or path_matches(nb, na):
        return True
    pa, pb = static_prefix(na), static_prefix(nb)
    if pa == "" or pb == "":
        # Wildcard at root level — compare if either is a full recursive wildcard.
        return "**" in na or "**" in nb or ("/" not in na and "/" not in nb)
    # Check whether one static prefix starts with the other.
    if pa.startswith(pb) or pb.startswith(pa):
        # If the shorter prefix covers a directory with **, they overlap.
        shorter, shorter_pat = (pa, na) if len(pa) <= len(pb) else (pb, nb)
        longer, longer_pat = (pb, nb) if len(pa) <= len(pb) else (pa, na)
        if "**" in shorter_pat:
            return True
        # Same directory level without **: check single-segment tail.
        tail = longer[len(shorter) :]
        if "/" not in tail.strip("/") and ("*" in shorter_pat or "*" in longer_pat):
            return True
    return False


def validate_tasks_file(data: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if data.get("protocol") != "macaw":
        errors.append("protocol must be 'macaw'")
    tasks = data.get("tasks")
    if not isinstance(tasks, list):
        return errors + ["tasks must be a list"]

    seen_ids: set[str] = set()
    active_tasks: list[dict[str, Any]] = []
    for i, task in enumerate(tasks):
        cid = task.get("contract_id", f"<index {i}>")
        if cid in seen_ids:
            errors.append(f"SCHEMA_INVALID: duplicate contract_id '{cid}'")
        seen_ids.add(cid)
        for req in ("contract_id", "assigned_agent", "status", "allowed_paths"):
            if req not in task or task[req] in ("", None):
                errors.append(f"SCHEMA_INVALID: task '{cid}' missing '{req}'")
        status = task.get("status")
        if status not in VALID_STATES:
            errors.append(f"SCHEMA_INVALID: task '{cid}' invalid status '{status}'")
        if not isinstance(task.get("allowed_paths"), list) or not task["allowed_paths"]:
            errors.append(f"SCHEMA_INVALID: task '{cid}' allowed_paths must be a non-empty list")
        if status in ACTIVE_STATES:
            active_tasks.append(task)

    # Pairwise overlap check across active tasks owned by different agents.
    for i in range(len(active_tasks)):
        for j in range(i + 1, len(active_tasks)):
            t1, t2 = active_tasks[i], active_tasks[j]
            if t1["assigned_agent"] == t2["assigned_agent"]:
                continue
            for p1 in t1["allowed_paths"]:
                for p2 in t2["allowed_paths"]:
                    if patterns_overlap(p1, p2):
                        errors.append(
                            f"CONFLICT_DETECTED: active tasks '{t1['contract_id']}' "
                            f"({t1['assigned_agent']}, '{p1}') and '{t2['contract_id']}' "
                            f"({t2['assigned_agent']}, '{p2}') have overlapping allowed_paths"
                        )
    return errors


def git_changed_files(base: str) -> list[str]:
    res = subprocess.run(
        ["git", "diff", "--name-only", f"{base}...HEAD"],
        check=True,
        capture_output=True,
        text=True,
    )
    return [line.strip() for line in res.stdout.splitlines() if line.strip()]


def main() -> int:
    parser = argparse.ArgumentParser(description="Check MACAW .macaw/tasks.json ownership and conflicts")
    parser.add_argument("--tasks", default=".macaw/tasks.json", help="Path to tasks.json")
    parser.add_argument("--task-id", help="Verify changed files belong to this contract_id's allowed_paths")
    parser.add_argument("--git-diff-base", help="Git ref to diff against HEAD for changed files")
    parser.add_argument("--changed-files", nargs="*", help="Explicit changed file paths to verify")
    args = parser.parse_args()

    tasks_path = Path(args.tasks)
    if not tasks_path.exists():
        print(f"[FAIL] tasks file not found: {tasks_path}", file=sys.stderr)
        return 1

    data = json.loads(tasks_path.read_text(encoding="utf-8"))
    errors = validate_tasks_file(data)

    if args.task_id:
        matches = [t for t in data.get("tasks", []) if t.get("contract_id") == args.task_id]
        if not matches:
            errors.append(f"NOT_FOUND: contract_id '{args.task_id}' not found in {tasks_path}")
        else:
            task = matches[0]
            changed = list(args.changed_files or [])
            if args.git_diff_base:
                changed.extend(git_changed_files(args.git_diff_base))
            allowed = task.get("allowed_paths", [])
            for f in changed:
                nf = normalize_path(f)
                if not any(path_matches(nf, pat) for pat in allowed):
                    errors.append(
                        f"PERMISSION_DENIED: changed file '{nf}' is outside allowed_paths {allowed} "
                        f"for task '{args.task_id}'"
                    )

    if errors:
        for e in errors:
            print(f"[FAIL] {e}", file=sys.stderr)
        return 1

    print(f"[PASS] Ownership check passed ({len(data.get('tasks', []))} task(s) verified, 0 conflicts)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
