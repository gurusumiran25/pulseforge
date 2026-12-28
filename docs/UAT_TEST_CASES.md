# UAT Test Cases — PulseForge

## Purpose and execution rules
This is a proposed acceptance checklist for the synthetic portfolio demonstration, not evidence that UAT has been executed. Keep cases Not run until a tester records the tested commit, observed result and evidence. Use synthetic data and disposable local resources only.

## Test cases

| ID | Priority / area | Preconditions | Steps | Expected result | Status |
|---|---|---|---|---|---|
| PF-UAT-001 | Must — Synthetic generation | Development dependencies installed | Generate a seeded event batch using the documented CLI. | Events use documented event types and synthetic identifiers. | Not run |
| PF-UAT-002 | Must — Event contract | Ingestion API running | Submit one valid event and one event missing a required field. | Valid event passes validation; invalid event returns clear validation feedback. | Not run |
| PF-UAT-003 | Must — Persistence | Disposable SQLite database configured | Persist a valid event and query it. | Event is stored with expected identity and normalized fields. | Not run |
| PF-UAT-004 | Must — Deduplication | Storage test database available | Replay an event with the same event ID. | Documented duplicate-handling behavior is observed. | Not run |
| PF-UAT-005 | Should — Broker delivery | Disposable Kafka-compatible broker and topics available | Publish and consume a valid event. | Delivery is confirmed and consumer handling follows documented offset rules. | Not run |
| PF-UAT-006 | Should — Dead-letter path | Broker test environment available | Send a deliberately invalid message through the consumer path. | Invalid message is routed to the dead-letter path. | Not run |
| PF-UAT-007 | Must — Funnel metrics | Demo dataset generated | Run analytics and inspect session funnel counts. | Funnel stages follow documented session ordering and counts are consistent. | Not run |
| PF-UAT-008 | Must — Revenue metrics | Synthetic payments/refunds available | Run revenue analysis and inspect currency-separated results. | Amounts remain separated by currency and refund treatment follows definitions. | Not run |
| PF-UAT-009 | Must — Quality gate | Disposable warehouse demo available | Run the documented portfolio demo and inspect quality output. | Valid fixtures pass; invalid or stale fixtures are rejected by the quality gate. | Not run |
| PF-UAT-010 | Must — Dashboard | Dashboard dependencies and verified feed available | Launch dashboard and inspect funnel/payment metrics. | Dashboard renders expected metrics and labels data as synthetic. | Not run |
| PF-UAT-011 | Should — Monitoring | Monitoring database and sample snapshots available | Inspect latest snapshot and history endpoints. | Results match persisted records; no production SLA is implied. | Not run |
| PF-UAT-012 | Must — Recovery safeguards | Recovery preview module available | Run documented preview workflow and inspect proposed actions. | Recovery remains preview-only; no unapproved production action occurs. | Not run |
| PF-UAT-013 | Must — Architecture boundaries | Documentation available | Review streaming, scheduled warehouse and dashboard paths. | Reviewer can distinguish separate demonstrations from one always-on production pipeline. | Not run |

## Test execution record
For each case, record tester, date, tested commit SHA, environment, actual result, evidence link, defect ID and retest outcome.

| Role | Name | Decision | Date | Evidence |
|---|---|---|---|---|
| Product reviewer | To be assigned | Pending | — | — |
| Technical reviewer | To be assigned | Pending | — | — |

## Exit criteria
- All Must cases executed with evidence.
- No open critical/high-severity defects in the demonstrated path.
- Broker cases are marked blocked, not passed, when no disposable broker is available.
- Synthetic-data, hosting and pipeline-boundary limitations are understood.

**Sign-off is pending.** This checklist does not claim production acceptance or real-customer validation.
