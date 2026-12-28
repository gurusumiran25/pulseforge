# Requirements Traceability Matrix (RTM) — PulseForge

| Requirement | Implementation / evidence | Verification | Status / caveat |
|---|---|---|---|
| PF-BR-01 Synthetic journeys | `services/generator/`, `docs/event_catalogue.md` | Generator tests and seeded demo | Implemented; output may include current timestamps/UUIDs |
| PF-BR-02 Event validation | `contracts/`, `services/ingestion/` | Contract and API tests | Implemented for documented schema version |
| PF-BR-03 Persistence and deduplication | `services/storage/`, `services/streaming/` | Storage tests, broker integration workflow | Implemented; batch publication can be partial and replay behavior must be considered |
| PF-BR-04 Funnel and revenue metrics | `services/analytics/`, dbt models | Unit tests, warehouse parity and semantic checks | Implemented in demo paths; dashboard reads verified CSV rather than querying DuckDB directly |
| PF-BR-05 Freshness and quality | `services/quality/`, `services/monitoring/`, public-feed workflows | Quality-gate and feed-health workflow evidence | Implemented for defined checks; not a production observability SLA |
| PF-BR-06 Error context and recovery | Dead-letter handling, monitoring and preview-safe recovery modules | Broker tests and recovery tests | Partial; production automatic self-healing is disabled |
| PF-BR-07 Product dashboard | `apps/dashboard/`, hosted dashboard evidence | App tests and hosted browser acceptance | Implemented as synthetic demo; hosting may sleep |
| PF-BR-08 Automated validation/demo | `.github/workflows/`, `docs/PORTFOLIO_DEMO.md`, `docs/RELEASE_CHECKLIST.md` | Relevant workflow runs and one-command demo | Implemented across isolated checks; not one production deployment |
| PF-BR-09 Synthetic-data and boundary disclosure | README, case study and architecture docs | Documentation review | Documented; retain caveat in all external presentations |

## UAT scenarios
1. Generate a seeded synthetic event batch and inspect its schema.
2. Submit a valid event and verify acceptance; submit an invalid event and inspect validation feedback.
3. Replay an event and verify the documented deduplication behavior.
4. Run the documented local portfolio demo and inspect its summary.
5. Introduce a stale or invalid feed fixture and verify the quality gate fails closed.
6. Open the dashboard and verify funnel/payment metrics and synthetic-data labels.
7. Review the broker, scheduled warehouse and dashboard paths as separate demonstrations.

## Gaps and release gates
- Airflow orchestration remains a roadmap item.
- Continuous production monitoring and production deployment hardening remain incomplete.
- Production automatic self-healing is disabled by design.
- Hosted dashboard availability is not an SLA.
- Do not represent synthetic paid-session share as real customer conversion or business impact.

**Status convention:** Implemented = repository evidence exists; Partial = limited/demo implementation; Not evidenced = no supporting artifact located. Recheck workflow evidence before changing status.
