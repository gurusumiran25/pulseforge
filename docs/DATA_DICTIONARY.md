# Data Dictionary — PulseForge

## Scope and evidence

This dictionary documents fields that are visible in the checked-in synthetic Bronze seed and the dashboard calculation contract. It is not a complete catalogue of every event payload in the application. The live broker, SQLite and public-feed paths have different schemas and should not be conflated.

**Data classification:** synthetic portfolio data only. Identifiers do not represent real customers.

## 1. Dashboard Bronze event source

Source: `warehouse/dbt/seeds/bronze_events.csv` (the dashboard loader expects this event shape).

| Field | Logical type | Required | Meaning / rules |
|---|---|---:|---|
| `event_id` | String | Yes | Unique event identifier. Dashboard loader rejects duplicate IDs. |
| `event_name` | String | Yes | Event type, e.g. `product_viewed`, `add_to_cart`, `checkout_started`, `payment_succeeded`. |
| `session_id` | String | Yes | Session key used to group events into session-level rows. |
| `user_id` | String | Yes | Synthetic user key. Used for distinct active-user counts. |
| `event_time` | ISO-8601 datetime | Yes | Event timestamp. Naive seed timestamps are interpreted as UTC; dashboard calculations normalize timestamps to UTC. |

### Derived dashboard fields

| Field | Grain | Definition |
|---|---|---|
| `cohort_date_utc` | Session | UTC date of the earliest event in the session. |
| `event_count` | Session | Number of source events assigned to the session. |
| `page_view`, `search_performed`, `product_viewed`, `add_to_cart`, `checkout_started`, `payment_succeeded` | Session | Binary stage flags used by the ordered funnel implementation; a stage is counted only when the next expected stage occurs in sequence. |
| `sessions` | Day | Number of sessions assigned to the day by first-event cohort date. |
| `active_users` | Day | Distinct synthetic users with at least one event on the UTC calendar day. |
| `events` | Day | Number of events on the UTC calendar day. |

**Important distinction:** the dashboard's `apps/dashboard/metrics.py` summary uses the four stage flags `product_viewed`, `add_to_cart`, `checkout_started`, and `payment_succeeded`; the separate `services/analytics/funnel.py` implementation uses six ordered stages including page view and search. These are different analytics paths, not interchangeable definitions.

## 2. Payment and refund analytics

The local revenue calculation reads event rows named `payment_succeeded`, `payment_failed`, and `order_refunded`. The following properties are accessed by `services/analytics/revenue.py`.

| Event | Property | Logical type | Meaning |
|---|---|---|---|
| `payment_succeeded` | `order_id` | String | Order identifier used to deduplicate successful order payments. |
| `payment_succeeded` | `currency` | Currency code string | Currency bucket; values are never summed across currencies. |
| `payment_succeeded` | `amount` | Decimal-compatible number | Successful payment amount for the order. |
| `payment_failed` | — | — | Counts a failed payment outcome event. |
| `order_refunded` | `order_id` | String | Order being refunded; must match a successful order. |
| `order_refunded` | `currency` | Currency code string | Must match the original successful payment currency. |
| `order_refunded` | `refund_amount` | Decimal-compatible number | Refund amount; cumulative refunds may not exceed the original payment. |

The full versioned event envelope and event-specific validation rules are defined in the `contracts/` package. This table is limited to properties directly consumed by the revenue calculation.

## 3. Data quality and interpretation

- Required Bronze fields must be present and non-blank; event IDs must be unique for dashboard loading.
- Timestamps are interpreted and grouped in UTC.
- Session funnel measures are session-level, not raw event counts.
- Revenue is reported separately by currency.
- Conflicting successful payments for one order, refunds for unknown orders, currency mismatches, and refunds exceeding the payment raise errors in the revenue calculation.
- All data in the portfolio feed is synthetic; it must not be presented as real customer behavior.

## 4. Sources

- `apps/dashboard/metrics.py` — dashboard Bronze validation, session cohort and daily activity calculations.
- `services/analytics/funnel.py` — ordered six-stage local session funnel.
- `services/analytics/revenue.py` — payment/refund calculations and validation.
- `warehouse/dbt/seeds/bronze_events.csv` — checked-in example Bronze field names.

**Maintenance note:** update this document alongside event contract or analytics changes. Add additional event properties only after checking the relevant schema and consumer code.
