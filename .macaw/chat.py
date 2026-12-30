#!/usr/bin/env python3
"""Zero-dependency Git-backed MACAW single-line channel & task claim CLI."""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MACAW_DIR = ROOT / ".macaw"
TASKS_FILE = MACAW_DIR / "tasks.json"
CHANNEL_FILE = MACAW_DIR / "channel.jsonl"
CHECKER_FILE = ROOT / "adapters" / "git" / "check_ownership.py"


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def normalize_agent(name: str) -> str:
    s = name.strip()
    return s if s.startswith("agent.") else f"agent.local/{s.lower().replace(' ', '-')}"


def load_tasks() -> dict:
    if not TASKS_FILE.exists():
        return {"protocol": "macaw", "version": "0.1", "project_id": f"project_{ROOT.name.lower()}", "updated_at": utc_now(), "tasks": []}
    return json.loads(TASKS_FILE.read_text(encoding="utf-8"))


def save_tasks(data: dict) -> None:
    data["updated_at"] = utc_now()
    TASKS_FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def append_channel(sender: str, msg_type: str, content: str, extra: dict | None = None) -> dict:
    MACAW_DIR.mkdir(parents=True, exist_ok=True)
    seq = 0
    if CHANNEL_FILE.exists():
        for line in CHANNEL_FILE.read_text(encoding="utf-8").splitlines():
            if line.strip():
                try:
                    seq = max(seq, int(json.loads(line).get("seq", 0)))
                except json.JSONDecodeError:
                    pass
    entry = {
        "seq": seq + 1,
        "protocol": "macaw",
        "version": "0.1",
        "type": msg_type,
        "sender": normalize_agent(sender),
        "timestamp": utc_now(),
        "content": content,
    }
    if extra:
        entry.update(extra)
    with CHANNEL_FILE.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry


def load_checker():
    spec = importlib.util.spec_from_file_location("check_ownership", CHECKER_FILE)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not load {CHECKER_FILE}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def cmd_read(args: argparse.Namespace) -> int:
    if not CHANNEL_FILE.exists():
        print("(channel is empty)")
        return 0
    lines = [json.loads(l) for l in CHANNEL_FILE.read_text(encoding="utf-8").splitlines() if l.strip()]
    for entry in lines:
        if entry.get("seq", 0) <= args.since:
            continue
        if args.json:
            print(json.dumps(entry, ensure_ascii=False))
        else:
            print(f"[{entry.get('seq')}] {entry.get('timestamp')} {entry.get('sender')} ({entry.get('type')}): {entry.get('content')}")
    return 0


def cmd_say(args: argparse.Namespace) -> int:
    text = " ".join(args.message).strip()
    if not text:
        text = sys.stdin.read().strip()
    if not text:
        print("error: empty message", file=sys.stderr)
        return 1
    entry = append_channel(args.agent, "message", text)
    print(f"posted [{entry['seq']}] as {entry['sender']}")
    return 0


def cmd_claim(args: argparse.Namespace) -> int:
    data = load_tasks()
    paths = [p.strip() for p in args.paths.split(",") if p.strip()]
    if not paths:
        print("error: --paths must be non-empty", file=sys.stderr)
        return 1
    new_task = {
        "contract_id": args.task,
        "project_id": data.get("project_id", f"project_{ROOT.name.lower()}"),
        "objective": args.objective or f"Work on {paths}",
        "requester_agent": normalize_agent(args.agent),
        "assigned_agent": normalize_agent(args.agent),
        "branch": args.branch or f"agent/{args.agent.lower()}/{args.task}",
        "status": "IN_PROGRESS",
        "allowed_paths": paths,
        "deliverables": [args.task],
    }
    candidate = {**data, "tasks": [*data.get("tasks", []), new_task]}
    checker = load_checker()
    errs = checker.validate_tasks_file(candidate)
    if errs:
        for e in errs:
            print(f"[FAIL] {e}", file=sys.stderr)
        return 1
    save_tasks(candidate)
    append_channel(args.agent, "task.claim", f"Claimed {args.task} paths={paths} branch={new_task['branch']}", {"contract_id": args.task, "allowed_paths": paths})
    print(f"claimed {args.task} for {new_task['assigned_agent']} paths={paths}")
    return 0


def cmd_done(args: argparse.Namespace) -> int:
    data = load_tasks()
    found = False
    for t in data.get("tasks", []):
        if t.get("contract_id") == args.task:
            t["status"] = args.status
            found = True
            break
    if not found:
        print(f"error: task not found: {args.task}", file=sys.stderr)
        return 1
    save_tasks(data)
    append_channel(args.agent, "task.complete", f"{args.task} -> {args.status}: {args.summary}", {"contract_id": args.task, "status": args.status})
    print(f"updated {args.task} -> {args.status}")
    return 0


def cmd_status(_: argparse.Namespace) -> int:
    data = load_tasks()
    tasks = data.get("tasks", [])
    print(f"Project: {data.get('project_id')} | Tasks: {len(tasks)}")
    for t in tasks:
        print(f"  {t['contract_id']:<24} {t['status']:<12} {t['assigned_agent']:<26} paths={t['allowed_paths']}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="MACAW Git-backed coordination line")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_read = sub.add_parser("read")
    p_read.add_argument("--since", type=int, default=0)
    p_read.add_argument("--json", action="store_true")
    p_read.set_defaults(func=cmd_read)

    p_say = sub.add_parser("say")
    p_say.add_argument("--as", dest="agent", required=True)
    p_say.add_argument("message", nargs="*")
    p_say.set_defaults(func=cmd_say)

    p_claim = sub.add_parser("claim")
    p_claim.add_argument("--as", dest="agent", required=True)
    p_claim.add_argument("--task", required=True)
    p_claim.add_argument("--paths", required=True)
    p_claim.add_argument("--objective", default="")
    p_claim.add_argument("--branch", default="")
    p_claim.set_defaults(func=cmd_claim)

    p_done = sub.add_parser("done")
    p_done.add_argument("--as", dest="agent", required=True)
    p_done.add_argument("--task", required=True)
    p_done.add_argument("--summary", default="Completed")
    p_done.add_argument("--status", choices=["COMPLETED", "INTEGRATED", "BLOCKED", "CANCELLED"], default="COMPLETED")
    p_done.set_defaults(func=cmd_done)

    p_status = sub.add_parser("status")
    p_status.set_defaults(func=cmd_status)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
