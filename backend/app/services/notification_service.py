from __future__ import annotations

from datetime import datetime
from pathlib import Path

LOG_FILE = Path("notification.log")


def notify_pending_validation(sample_code: str) -> None:
    message = f"[{datetime.utcnow().isoformat()}] Pending validation for sample {sample_code}\n"
    with LOG_FILE.open("a", encoding="utf-8") as fh:
        fh.write(message)
