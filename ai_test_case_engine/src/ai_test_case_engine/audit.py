
"""Append-only JSONL audit event helper."""
import json
from datetime import datetime, timezone
from pathlib import Path

def record_event(path, event, actor="system", run_id=None, details=None):
    item={"timestamp":datetime.now(timezone.utc).isoformat(),"actor":actor,
          "event":event,"run_id":run_id,"details":details or {}}
    p=Path(path); p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("a",encoding="utf-8") as f: f.write(json.dumps(item,ensure_ascii=False)+"\n")
    return item
