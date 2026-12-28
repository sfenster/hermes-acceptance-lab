"""Latest state per ticket and deterministic aggregate counts."""
from .model import STATUSES, parse_timestamp

def summarize(updates):
    latest = {}
    for update in updates:
        stamp = parse_timestamp(update.updated_at)
        previous = latest.get(update.ticket_id)
        if previous is None or stamp >= previous[0]:
            latest[update.ticket_id] = (stamp, update)
    teams = {}
    totals = dict.fromkeys(STATUSES, 0)
    for _, update in latest.values():
        counts = teams.setdefault(update.team, dict.fromkeys(STATUSES, 0))
        counts[update.status] += 1
        totals[update.status] += 1
    return {"teams": {team: teams[team] for team in sorted(teams)},
            "totals": totals, "ticket_count": len(latest)}
