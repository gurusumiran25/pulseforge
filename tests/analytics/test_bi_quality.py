from datetime import datetime, timezone

from services.analytics.bi_quality import quality_metrics


def fixture():
    return {
        "FactEvent.csv": b"event_id,session_id,user_id,event_name,event_time_utc,date_utc\ne1,s1,u1,page_view,2026-11-22T00:00:00Z,2026-11-22\n",
        "FactSession.csv": b"session_id\ns1\n",
        "DimCustomer.csv": b"user_id\nu1\n",
        "DimDate.csv": b"date_utc\n2026-11-22\n",
    }


def test_clean_snapshot():
    result = quality_metrics(fixture(), datetime(2026, 11, 23, tzinfo=timezone.utc))
    assert result["event_quality_pass"]
    assert result["event_age_hours"] == 24
    assert result["duplicate_events"] == 0


def test_duplicate_and_orphan():
    tables = fixture()
    tables["FactEvent.csv"] += b"e1,s2,u2,,2026-11-22T00:00:00Z,2026-11-21\n"
    result = quality_metrics(tables, datetime(2026, 11, 23, tzinfo=timezone.utc))
    assert not result["event_quality_pass"]
    for key in ("duplicate_events", "missing_event_fields", "orphan_event_sessions",
                "orphan_event_customers", "orphan_event_dates"):
        assert result[key] == 1


def test_stale_snapshot():
    assert not quality_metrics(fixture(), datetime(2026, 11, 25, tzinfo=timezone.utc))["event_quality_pass"]
