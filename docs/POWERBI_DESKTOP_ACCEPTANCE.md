# Native Power BI Desktop acceptance

User-provided screenshots on 2026-11-29, using the fourteen-day acceptance bundle from run 46282858151, artifact 15318722948.

Insights page, November 16–22: session growth 0.00%, rolling seven-day sessions 4.0, current and prior bars consistent with 28 each (exact labels not displayed).

Data quality page, November 9–22: 261 events, 56 sessions, zero duplicate events, missing event fields, orphan event sessions, orphan event customers and orphan event dates. Latest event UTC 2026-11-22 12:02:30, age 172.6 hours, status FAIL as expected for historical data exceeding the 48-hour freshness threshold.

These observations establish native execution of the displayed measures and date filtering, not exhaustive execution of all 42 measures or live Service refresh. Screenshots are user-provided evidence in the conversation, not independently captured or stored in this repository. Conditional card coloring is not visibly established. Production publication, final exact-commit CI and release remain pending.
