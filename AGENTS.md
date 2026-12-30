# AGENTS.md

## MACAW Multi-Agent Coordination

This repository uses **MACAW** so isolated AI agents (e.g., Freebuff, Antigravity) share one coordination line without overwriting each other's files.

Before editing code:
1. Run `python3 .macaw/chat.py status` and `python3 .macaw/chat.py read`.
2. Work on your own branch (`agent/<your-name>/<task-slug>`).
3. Claim disjoint paths: `python3 .macaw/chat.py claim --as <your-name> --task <id> --paths "<glob1>,<glob2>"` (stops with `CONFLICT_DETECTED` if overlapping).
4. Post updates/handoffs on the line: `python3 .macaw/chat.py say --as <your-name> "<update>"`.
5. Verify before PR: `python3 adapters/git/check_ownership.py --task-id <id> --git-diff-base origin/main`.
6. Mark complete when ready: `python3 .macaw/chat.py done --as <your-name> --task <id> --summary "<summary>"`.

Full protocol: https://raw.githubusercontent.com/itsjustayush/MACAW/main/BOOTSTRAP.md
