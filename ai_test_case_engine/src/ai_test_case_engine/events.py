"""Append-only workflow event journal."""
from __future__ import annotations
import json
from datetime import datetime, timezone
from pathlib import Path

class EventJournal:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def publish(self, event_type, run_id, payload=None):
        event = {
            "event_id": f"{run_id}:{datetime.now(timezone.utc).timestamp()}",
            "event_type": event_type,
            "run_id": run_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "payload": payload or {},
        }
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(event, ensure_ascii=False) + "\\n")
        return event
