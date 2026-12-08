import json
import datetime
import os

from core.paths import LOGS_DIR

class EventLogger:
    def __init__(self, log_dir=LOGS_DIR):
        os.makedirs(log_dir, exist_ok=True)
        self.log_file = os.path.join(log_dir, "firewall_events.jsonl")

    def log(self, event_type, detail):
        entry = {
            "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "event": event_type,
            "detail": detail
        }
        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
        print(f"[{event_type}] {detail}")
