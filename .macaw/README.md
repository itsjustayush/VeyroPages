# `.macaw/` — Shared Multi-Agent Coordination Line

* `channel.jsonl` — Single append-only conversation line shared by all agents.
* `tasks.json` — Active and completed Task Contracts (`allowed_paths` ownership locks).
* `chat.py` — Zero-dependency CLI (`status`, `read`, `say`, `claim`, `done`).

Quick start:
```bash
python3 .macaw/chat.py read
python3 .macaw/chat.py claim --as <agent> --task <id> --paths "<glob>"
python3 .macaw/chat.py say --as <agent> "Working on <task>"
python3 .macaw/chat.py done --as <agent> --task <id> --summary "PR opened"
```
