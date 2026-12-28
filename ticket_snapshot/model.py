"""Validated ticket updates and strict UTC timestamps."""
from dataclasses import dataclass
from datetime import datetime, timezone
import re

STATUSES = ("open", "pending", "closed")

def parse_timestamp(value: str) -> datetime:
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z", value):
        raise ValueError("timestamp must use YYYY-MM-DDTHH:MM:SSZ")
    try:
        return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    except ValueError as exc:
        raise ValueError("timestamp contains an invalid calendar date or time") from exc

@dataclass(frozen=True)
class TicketUpdate:
    ticket_id: str
    updated_at: str
    status: str
    team: str

    def __post_init__(self):
        for name in ("ticket_id", "team"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} must be a nonempty string")
        if self.status not in STATUSES:
            raise ValueError("status must be open, pending or closed")
        parse_timestamp(self.updated_at)
