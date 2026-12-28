# Business Requirements Document (BRD) — PulseForge

## 1. Purpose
Describe the business needs and requirements for PulseForge, a synthetic product-intelligence and data-reliability portfolio platform. It is a demonstrator assembled from related pipeline paths, not a continuously deployed production analytics service.

## 2. Business problem
An e-commerce product team needs consistent visibility into customer journeys, conversion and payment outcomes. Analytics become less trustworthy when event payloads are invalid, duplicated, delayed or transformed inconsistently.

## 3. Objectives
- Generate synthetic customer events for repeatable analysis.
- Validate event contracts at ingestion boundaries.
- Persist and process events with documented duplicate and failure behavior.
- Produce consistent session, funnel and revenue metrics.
- Apply data-quality, freshness and integrity checks before publication.
- Expose useful product analytics and operational status to reviewers.

## 4. Stakeholders
| Stakeholder | Need |
|---|---|
| Product analyst | Funnel, session and payment metrics |
| Data engineer | Validated ingestion and reliable processing |
| Operations analyst | Freshness, quality status and failure context |
| Product manager | Clear dashboard definitions and trends |
| Portfolio reviewer | Reproducible demo and transparent system boundaries |

## 5. Scope
**In scope:** synthetic event generation; versioned event contracts; FastAPI ingestion; Kafka-compatible streaming modules; SQLite persistence; analytics; dbt/DuckDB warehouse demonstration; quality and monitoring checks; Streamlit dashboard; CI evidence.

**Out of scope:** real customer data, production service-level guarantees, continuous production monitoring, autonomous production recovery, verified commercial conversion uplift and a claim that the broker, scheduled warehouse feed and dashboard are a single always-on production pipeline.

## 6. Business requirements
| ID | Requirement | Priority |
|---|---|---|
| PF-BR-01 | Generate documented synthetic customer journeys and events. | Must |
| PF-BR-02 | Validate event schema and event-specific fields before accepting records. | Must |
| PF-BR-03 | Persist accepted events and define duplicate/replay behavior. | Must |
| PF-BR-04 | Produce documented session, funnel and payment/revenue metrics. | Must |
| PF-BR-05 | Detect stale, invalid or inconsistent data before treating outputs as trustworthy. | Must |
| PF-BR-06 | Provide actionable error context and safe recovery behavior. | Should |
| PF-BR-07 | Present product metrics and data-health context in a dashboard. | Must |
| PF-BR-08 | Provide repeatable automated validation and a reviewer-ready demo. | Must |
| PF-BR-09 | Label synthetic data and disclose boundaries between pipeline demonstrations. | Must |

## 7. Non-functional requirements
- **Data integrity:** validate schema, preserve event identity and verify published artifacts.
- **Reliability:** make failure, retry, dead-letter and recovery behavior explicit.
- **Observability:** expose freshness, quality and diagnostic context.
- **Reproducibility:** provide documented setup and automated checks.
- **Security/privacy:** use synthetic data and keep secrets out of source control.
- **Maintainability:** separate contracts, ingestion, storage, analytics and dashboard responsibilities.

## 8. Assumptions and dependencies
Synthetic event generation is the source of demonstration activity. Broker-backed workflows require a reachable Kafka-compatible broker. The dashboard's scheduled public-feed path is separate from live broker integration. Hosted free-tier availability is not an uptime commitment.

## 9. Success measures
Successful contract and pipeline tests, correct metric reconciliation, detection of deliberately stale/corrupt data, verified publication and a dashboard that labels the data as synthetic. No commercial uplift or production SLA is claimed.

## 10. Acceptance
A reviewer can follow documented setup instructions, inspect metric definitions and automated evidence, and understand which paths are independently demonstrated. Refer to the RTM for requirement mapping and gaps.
