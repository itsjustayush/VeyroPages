# VeyroPages — MACAW Task Board

Shared coordination board backed by [`.macaw/tasks.json`](.macaw/tasks.json) and conversation line [`.macaw/channel.jsonl`](.macaw/channel.jsonl).

```bash
python3 .macaw/chat.py status
python3 .macaw/chat.py read
python3 .macaw/chat.py claim --as <agent> --task <id> --paths "<glob>"
python3 .macaw/chat.py say --as <agent> "<update>"
```
