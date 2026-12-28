"""CSV loading; validation completes before any report is produced."""
import csv
from .model import TicketUpdate

FIELDS = ["ticket_id", "updated_at", "status", "team"]

def load_updates(stream):
    reader = csv.DictReader(stream, strict=True)
    try:
        if reader.fieldnames != FIELDS:
            raise ValueError("CSV header must be ticket_id,updated_at,status,team")
        updates = []
        for row in reader:
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"CSV row ending at line {reader.line_num} has wrong field count")
            try:
                updates.append(TicketUpdate(**row))
            except ValueError as exc:
                raise ValueError(f"CSV row ending at line {reader.line_num}: {exc}") from exc
        return updates
    except csv.Error as exc:
        raise ValueError(f"invalid CSV: {exc}") from exc
