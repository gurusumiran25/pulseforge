# KPI Definitions — PulseForge

## Scope

This document defines the metrics implemented in the checked-in analytics code. PulseForge uses synthetic e-commerce events; these measures are for a portfolio demonstration and are not real commercial performance.

There are multiple analytics paths in the repository. The source path is named for each metric to avoid implying that separate demonstrations share one identical calculation.

## 1. Ordered session funnel

**Implementation:** `services/analytics/funnel.py`

**Grain:** one row per session, with event order determined by `event_time` and then `event_id`.

| KPI | Definition |
|---|---|
| Total sessions | Count of distinct `session_id` values in the event store. |
| Stage sessions | Number of sessions that reach the stage as the next expected event in the ordered sequence: page_view → search_performed → product_viewed → add_to_cart → checkout_started → payment_succeeded. |
| Overall conversion % | Stage sessions ÷ total sessions × 100. |
| Step conversion % | Current stage sessions ÷ previous stage sessions × 100. First stage is not applicable. |
| Drop-off sessions | Previous stage sessions − current stage sessions. First stage is not applicable. |

A session must follow the defined order to advance through the funnel. The implementation counts at most one occurrence of each next stage per session. This is an ordered event-sequence funnel, not a simple “ever occurred” stage count.

## 2. Payment outcome and revenue

**Implementation:** `services/analytics/revenue.py`

| KPI | Definition |
|---|---|
| Successful payment events | Count of `payment_succeeded` event rows read by the calculation. |
| Failed payment events | Count of `payment_failed` event rows read by the calculation. |
| Payment outcome events | Successful payment events + failed payment events. |
| Payment success % | Successful payment events ÷ payment outcome events × 100; returns 0 when there are no outcomes. |
| Refund events | Count of `order_refunded` event rows. |
| Duplicate successful payment events | Additional successful payment events for an order when amount and currency match the first successful payment. Conflicting values raise an error. |
| Gross payment value | Sum of one accepted successful payment amount per unique order, grouped by currency. |
| Refund value | Sum of refund amounts for the matching orders, grouped by currency. |
| Net payment value | Gross payment value − refund value, within each currency. |
| Unique successful orders | Count of unique orders with a successful payment, within each currency. |
| Average order value | Gross payment value ÷ unique successful orders, within each currency; 0 when there are no orders. |

**Currency rule:** never add amounts from different currencies. Refunds must reference a successful order, match its currency, and not exceed its payment amount.

**Interpretation note:** payment success % is event-based, not unique-order-based. Duplicate successful payment events can affect the numerator and denominator; use the unique-order and duplicate-event outputs when interpreting payment reliability.

## 3. Public dashboard feed metrics

**Implementation:** `apps/dashboard/metrics.py`

| KPI | Definition |
|---|---|
| Events | Number of valid rows in the Bronze CSV. |
| Sessions | Number of distinct session IDs. |
| Users | Number of distinct user IDs across the selected event rows. |
| Paid sessions | Number of sessions with a `payment_succeeded` event flag. |
| Paid-session share | Paid sessions ÷ sessions × 100. |
| Daily sessions | Sessions assigned to the date of their earliest event in UTC. |
| Daily active users | Distinct user IDs with at least one event on the UTC calendar day. |
| Daily events | Number of events whose UTC event date is that day. |

The dashboard's four-stage session summary uses stage-presence flags for `product_viewed`, `add_to_cart`, `checkout_started`, and `payment_succeeded`; it is not the same ordered six-stage funnel defined in section 1. A session can have a stage-presence flag even when an earlier stage is absent.

## 4. Metric governance

- Always display the synthetic-data disclaimer with these KPIs.
- Keep currencies separate.
- State whether a metric is event-, order-, session-, or user-grain.
- Do not describe paid-session share as real customer conversion, revenue lift, or business impact.
- When comparing results, identify the analytics path and source dataset/feed snapshot.
- Reconcile changes to the relevant tests before updating the definitions.

## 5. Source references

- `services/analytics/funnel.py`
- `services/analytics/revenue.py`
- `apps/dashboard/metrics.py`
- `docs/architecture.md`
