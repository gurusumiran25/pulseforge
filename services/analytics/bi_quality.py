"""Compute observable quality diagnostics from curated BI CSVs."""
import csv
import io
from collections import Counter
from datetime import datetime, timezone


def quality_metrics(tables, now=None):
    now = now or datetime.now(timezone.utc)
    if now.tzinfo is None:
        raise ValueError("Timezone-aware clock required")

    def rows(name):
        return list(csv.DictReader(io.StringIO(tables[name + ".csv"].decode())))

    events = rows("FactEvent")
    sessions = rows("FactSession")
    event_ids = Counter(r["event_id"] for r in events)
    session_ids = {r["session_id"] for r in sessions}
    customer_ids = {r["user_id"] for r in rows("DimCustomer")}
    dates = {r["date_utc"] for r in rows("DimDate")}
    missing = sum(not r.get(k) for r in events for k in
                  ("event_id", "session_id", "user_id", "event_name", "event_time_utc", "date_utc"))
    duplicates = sum(n - 1 for n in event_ids.values())
    orphan_sessions = sum(r["session_id"] not in session_ids for r in events)
    orphan_customers = sum(r["user_id"] not in customer_ids for r in events)
    orphan_dates = sum(r["date_utc"] not in dates for r in events)
    latest = max((datetime.fromisoformat(r["event_time_utc"].replace("Z", "+00:00"))
                  for r in events if r.get("event_time_utc")), default=None)
    age = (now - latest).total_seconds() / 3600 if latest else None
    return {"events": len(events), "sessions": len(sessions),
            "duplicate_events": duplicates, "missing_event_fields": missing,
            "orphan_event_sessions": orphan_sessions, "orphan_event_customers": orphan_customers,
            "orphan_event_dates": orphan_dates, "latest_event_utc": latest.isoformat() if latest else None,
            "event_age_hours": age,
            "event_quality_pass": bool(events) and not any((duplicates, missing, orphan_sessions,
                orphan_customers, orphan_dates)) and age is not None and 0 <= age <= 48}
