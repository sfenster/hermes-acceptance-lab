"""Latest state per ticket and deterministic aggregate counts."""
from .model import STATUSES, parse_timestamp

def summarize(updates, as_of=None):
    """Summarize the latest eligible ticket state.

    ``as_of`` is an optional strict UTC timestamp string.  When supplied, only
    rows whose timestamp is less than or equal to it are considered (the cutoff
    is inclusive).  ``None`` means no cutoff.  Invalid values raise ValueError.
    The input sequence and its records are never mutated.
    """
    cutoff = None if as_of is None else parse_timestamp(as_of)
    latest = {}
    for update in updates:
        stamp = parse_timestamp(update.updated_at)
        if cutoff is not None and stamp > cutoff:
            continue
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
