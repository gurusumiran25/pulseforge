# PulseForge

**Synthetic Product Intelligence & Data Reliability Platform**

[![Tests](https://github.com/gurusumiran25/pulseforge/actions/workflows/tests.yml/badge.svg)](https://github.com/gurusumiran25/pulseforge/actions/workflows/tests.yml)

PulseForge is an actively developed Python portfolio project exploring synthetic e-commerce event generation, validated ingestion, Kafka-compatible streaming, SQLite persistence, product analytics, data quality, monitoring, and controlled recovery.

**Status:** The repository includes a reproducible synthetic end-to-end portfolio demonstration and isolated broker-backed CI, but it is **not a production-deployed analytics platform**. Live broker integration, continuously deployed monitoring, and automatic production self-healing are not covered by the standard CI workflow.

## Latest public synthetic feed snapshot

<sub>Published 2026-12-28 UTC · synthetic demonstration data, not real customer activity</sub>

| Feed metric | Latest value |
| --- | ---: |
| Events | 2,673 |
| Sessions | 560 |
| Sessions with payment | 256 |
| Paid-session share | 45.71% |
| Semantic quality checks | 8 passed |

Evidence: [scheduled publisher run #37](https://github.com/gurusumiran25/pulseforge/actions/runs/52273674307) · [remote feed smoke #71](https://github.com/gurusumiran25/pulseforge/actions/runs/52273806042) · [independent feed-health monitor #74](https://github.com/gurusumiran25/pulseforge/actions/runs/52273806144) · [full case study](docs/PORTFOLIO_CASE_STUDY.md).

This is a dated synthetic snapshot; the public feed refreshes automatically. The paid-session share is not real customer conversion or business impact.

## Explore the portfolio

- [Professional portfolio case study](docs/PORTFOLIO_CASE_STUDY.md) — business objectives, architecture, synthetic metrics and engineering tradeoffs.

- [Public synthetic analytics dashboard](https://pulseforge-analytics.streamlit.app/) — free hosting may require a wake-up; [hosted Chromium acceptance passed on 2026-12-28](https://github.com/gurusumiran25/pulseforge/actions/runs/52297534051) (synthetic demo; not a production deployment).
![Live hosted dashboard screenshot](docs/assets/hosted-dashboard.png)

- [Architecture and engineering boundaries](docs/architecture.md)
- [Reproducible demo and interview talking points](docs/PORTFOLIO_DEMO.md)
- [Release acceptance checklist](docs/RELEASE_CHECKLIST.md)

### Business use case

A synthetic e-commerce team needs to understand conversion, payment outcomes and customer purchase patterns while detecting unreliable source data. PulseForge demonstrates event validation, session funnels, currency-separated payment analytics, RFM segmentation and integrity-checked publication. All events and customer identifiers are synthetic; metrics are demonstration results, not commercial outcomes.

## Engineering goals

- Model versioned, validated e-commerce events.
- Preserve events safely across API, broker, and storage boundaries.
- Compute session-level funnel and order-level revenue metrics.
- Simulate daily customer activity with run consistency and execution locks.
- Detect data quality problems and produce monitoring snapshots and alerts.
- Require explicit authorization for recovery; fail closed by default.

## Technology

| Concern | Implementation |
| --- | --- |
| Language | Python 3.10+ |
| API | FastAPI, Uvicorn |
| Validation | Pydantic v2 |
| Streaming | Redpanda-compatible Kafka, `confluent-kafka` |
| Persistence | SQLite |
| Analytics | Python, SQL |
| Warehouse | dbt, DuckDB |
| Dashboard | Streamlit |
| Tests and tooling | pytest, HTTPX, Ruff |
| Local broker configuration | Docker Compose |
| CI | GitHub Actions, Ubuntu / Python 3.12 |

## Implemented capabilities

| Area | Current implementation | Boundary |
| --- | --- | --- |
| Synthetic events | Customer journeys, seeded decision-making, batch JSONL generation | UUIDs and current timestamps mean output is not byte-for-byte deterministic |
| Event contracts | Versioned Pydantic envelope, UTC normalization, event-specific property checks | Schema version 1 |
| Ingestion | `/health`, `/v1/events`, `/v1/events/batch` | Publishing requires a reachable broker; batch sends are not atomic |
| Streaming | Delivery-confirmed producer, consumer, explicit offset commits, dead-letter handling | Live broker validation is separate from standard CI |
| Storage | SQLite event storage, event-ID deduplication, bulk inserts | Local storage, not a warehouse |
| Daily simulation | Customer selection, persona journeys, run ledger, execution locking | Operational runs write data; dry-run is available |
| Analytics | Ordered session funnel; payments, refunds, and revenue by currency | Local Python/SQLite analysis |
| Data quality | Event scanning, integrity checks, scoring, volume anomaly detection | Requires appropriate source databases |
| Monitoring | Metrics, alerts, SQLite snapshots, read-only API | Not continuously deployed |
| Recovery | Run-consistency checks, policy controls, bounded components, preview planning | Production automatic self-healing is **disabled** |

## Architecture

### Streaming path

```text
Synthetic events / API clients
            |
            v
Pydantic event validation
            |
            v
FastAPI ingestion
            |
            v
Redpanda / Kafka-compatible broker
            |
            v
Consumer ---------> Invalid events: dead-letter topic
            |
            v
SQLite event store
            |
            v
Funnel and revenue analytics / data quality checks
```

The consumer commits offsets only after appropriate message handling. An invalid event is routed to the dead-letter topic before the offset is committed. Batch ingestion may partially publish; retrying may produce duplicate broker messages.

### Daily simulation and reliability path

```text
Daily simulation CLI
        |
        v
Execution lock and atomic customer selection
        |
        v
Persona journey generation
        |
        v
SQLite event persistence and run ledger
        |
        v
Consistency checks, quality assessment, metrics and alerts
        |
        v
Preview-only self-healing decisions
```

These are related subsystems, **not** a claim of one continuously deployed production pipeline. See [architecture details](docs/architecture.md).

### Scheduled public analytics path

```text
Daily GitHub Actions publisher
        |
Synthetic journeys -> SQLite -> verified Bronze CSV
        |
dbt DuckDB Silver / Gold -> semantic quality gate
        |
Atomic Git commit of four public feed artifacts
        |
Streamlit verifies feed integrity -> product analytics
```

An independent feed-health workflow checks freshness and integrity. The hosted dashboard reads verified CSV rather than querying DuckDB directly. This batch path is separate from the live broker integration.

## Repository map

```text
contracts/                Versioned event contract and validation
services/generator/       Synthetic journeys and batch generation
services/ingestion/       FastAPI ingestion
services/streaming/       Kafka-compatible producer and consumer
services/storage/         SQLite event persistence
services/simulation/      Daily customer simulation and recovery helpers
services/analytics/       Funnel, revenue, Bronze export, batch orchestration and quality gates
services/quality/         Data quality reports and checks
services/monitoring/      Metrics, snapshots, alerts, monitoring and recovery
apps/dashboard/          Streamlit product analytics dashboard
services/monitoring/README.md  Monitoring reference
contracts/events/         Event envelope schema
.github/workflows/        Automated tests
```

## Reproducible portfolio environment

Install the complete portfolio dependency set with `python -m pip install -e ".[dev,portfolio]"`. This includes Streamlit and dbt DuckDB, which are intentionally optional in the core package. The [M44 clean-install workflow](.github/workflows/m44-release-smoke.yml) verifies dependency resolution, dashboard rendering, and the real quality-gated warehouse batch. See [release acceptance checklist](docs/RELEASE_CHECKLIST.md). These are isolated validations, not a deployed service.

## Local setup (fresh, isolated clone)

Prerequisites: Python 3.10+, Git; Docker/Compose only for broker-backed demonstrations.

**Windows PowerShell:**

```powershell
git clone https://github.com/gurusumiran25/pulseforge.git
cd pulseforge
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
python -m pytest -q
```

**macOS / Linux:**

```bash
git clone https://github.com/gurusumiran25/pulseforge.git
cd pulseforge
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
python -m pytest -q
```

These are instructions for an **isolated development clone**, not commands to run against existing operational databases. The standard GitHub Actions workflow installs development dependencies and runs pytest on Ubuntu with Python 3.12.

### Generate a synthetic batch

This command **writes** a JSONL file:

```powershell
python -m services.generator.batch_generator --sessions 1000 --seed 42 --output data/generated/customer_events.jsonl
```

### Preview daily simulation configuration

This command prints configuration without executing the simulation:

```powershell
python -m services.simulation.daily_cli --date 2026-11-16 --customers 100 --seed 42 --dry-run
```

Running the CLI without `--dry-run` writes to configured simulation/event databases and the run log. Review paths and obtain authorization before any operational execution.

### Ingestion API (requires broker for publication)

```powershell
python -m uvicorn services.ingestion.main:app --host 127.0.0.1 --port 8000
```

| Method | Path | Meaning |
| --- | --- | --- |
| GET | `/health` | API process health, **not** broker availability |
| POST | `/v1/events` | Validate and publish a single event |
| POST | `/v1/events/batch` | Validate and publish 1–1000 events; partial publication possible |

A Redpanda service definition exists in `docker-compose.yml`, but starting containers, creating topics, and running live Kafka tests are separate, explicitly controlled operations.

### Monitoring API

| Method | Path | Meaning |
| --- | --- | --- |
| GET | `/monitoring/health` | Monitoring database availability/integrity, not full platform health |
| GET | `/monitoring/latest` | Latest persisted monitoring snapshot |
| GET | `/monitoring/history?limit=10` | Recent snapshot summaries (limit 1–100) |

See [monitoring documentation](services/monitoring/README.md) for prerequisites and limitations.

## Event catalogue

The eight recognized event names are `page_view`, `search_performed`, `product_viewed`, `add_to_cart`, `checkout_started`, `payment_succeeded`, `payment_failed`, and `order_refunded`.

See [event catalogue](docs/event_catalogue.md) and `contracts/event_validation.py` for required fields and validation rules.

## Testing and safety

The standard CI workflow runs `python -m pytest` on Ubuntu / Python 3.12. Dedicated CI workflows separately test real Redpanda delivery (M26/M33), dbt quality gates (M43), clean-install dashboard and warehouse smoke tests (M44), and the real synthetic portfolio demo (M45). These checks do not constitute production deployment. Separately, [real hosted Chromium browser acceptance](https://github.com/gurusumiran25/pulseforge/actions/runs/46119491797) passed on candidate `920e3f284b8642301bbf13ce5184a79101b51f95`.

A dedicated GitHub Actions workflow verifies a disposable live Redpanda broker (M26); standard CI alone does not. CI success does **not** prove production deployment or all operational paths are error-free.

Recovery planning is preview-only by default. Production automatic self-healing is not enabled, and scheduler integration requires separate approval. Do not commit credentials, real customer data, operational databases, or sensitive reports.

## Roadmap

- [x] Event validation and synthetic generation
- [x] FastAPI ingestion modules
- [x] Kafka-compatible producer and consumer modules
- [x] SQLite persistence and duplicate handling
- [x] Funnel and revenue analytics
- [x] Daily customer simulation and execution locks
- [x] Data quality, monitoring, and preview-safe recovery foundations
- [x] GitHub Actions pytest workflow
- [x] Repeatable isolated real-broker integration validation (M26 GitHub Actions)
- [x] Bronze/Silver/Gold warehouse and dbt models (M20/M27)
- [x] Streamlit analytics dashboard and configurable CSV source (M21–M29)
- [ ] Airflow orchestration
- [ ] Continuous monitoring and production deployment hardening

## Scheduled public synthetic dashboard feed

The public-data pipeline runs daily via [GitHub Actions](.github/workflows/daily-public-feed.yml) at 02:30 UTC (08:00 IST). It generates a rolling 14-day synthetic dataset, builds real dbt DuckDB marts, checks semantic quality and publishes Bronze CSV, SHA-256 manifest, a privacy-minimal synthetic payment CSV, and status metadata together in `data/public/`. The independent [M55 feed-health monitor](.github/workflows/m55-public-feed-health.yml) runs at 06:00 UTC (11:30 IST) and fails when the published feed is stale (over 36 hours), corrupted or inconsistent with the quality status. Schedules can be delayed by GitHub and do not constitute an uptime SLA.

The Streamlit app supports this feed with `PULSEFORGE_PUBLIC_FEED=1` and verifies integrity before rendering. **The public Streamlit Community Cloud demo passed independent hosted Chromium browser acceptance on 2026-11-28** ([workflow and screenshot artifact](https://github.com/gurusumiran25/pulseforge/actions/runs/46119491797)); see [deployment and acceptance instructions](docs/M53_STREAMLIT_CLOUD.md). This is a separately scheduled synthetic warehouse pipeline, not continuously streaming Kafka events into DuckDB.

## Warehouse and dashboard

The repository includes dbt DuckDB Bronze/Silver/Gold transformations, a one-shot SQLite-to-Bronze batch builder with integrity manifests, a semantic quality gate, and a Streamlit dashboard. The dashboard reads Bronze-format CSV, not DuckDB directly. See [M43 quality-gate documentation](docs/M43_ENFORCED_WAREHOUSE_QUALITY.md) and [M44 setup](docs/M44_REPRODUCIBLE_SETUP.md).

## Portfolio demonstration

**One-command synthetic demo:** after installing `.[dev,portfolio]`, run `python -m services.analytics.portfolio_demo --output-root /tmp/pulseforge-demo --sessions 20` with a new empty output directory. This executes real SQLite → verified Bronze → dbt DuckDB → semantic quality → offline health and dashboard metric parity, writing a JSON summary. It does **not** start a broker or web server. See [M45 instructions](docs/M45_PORTFOLIO_DEMO.md), [portfolio evidence and interview talking points](docs/PORTFOLIO_DEMO.md) and [release checklist](docs/RELEASE_CHECKLIST.md). The real-broker and warehouse/dashboard parity checks are isolated CI integrations, **not** a continuously deployed production pipeline.

## Further documentation

- [Architecture](docs/architecture.md)
- [Event catalogue](docs/event_catalogue.md)
- [Monitoring reference](services/monitoring/README.md)
- [M18 safety and self-healing checkpoint](docs/M18_AUTOMATED_MONITORING.md)
- [Local-first decision](docs/decisions/0001-local-first.md)

**Project status (2026-11-28):** The frozen candidate `920e3f284b8642301bbf13ce5184a79101b51f95` passed [M77 exact-SHA validation](https://github.com/gurusumiran25/pulseforge/actions/runs/46119216023), [hosted browser acceptance](https://github.com/gurusumiran25/pulseforge/actions/runs/46119491797), [scheduled publisher evidence](https://github.com/gurusumiran25/pulseforge/actions/runs/46119695545), [monitor evidence](https://github.com/gurusumiran25/pulseforge/actions/runs/46120661713), [tracked-content scanning](https://github.com/gurusumiran25/pulseforge/actions/runs/46121166288) and [Gitleaks history scanning](https://github.com/gurusumiran25/pulseforge/actions/runs/46121418892). Synthetic portfolio demo only; official `v1.0.0` tag/release has not yet been published. See [release checklist](docs/RELEASE_CHECKLIST.md) for evidence limits.


### Data documentation

- [Data dictionary](docs/DATA_DICTIONARY.md) — field meanings, grain, required attributes and data-quality notes.
- [KPI definitions](docs/KPI_DEFINITIONS.md) — calculation logic, aggregation grain and interpretation boundaries.

## Business analysis documents

- [Business Requirements Document (BRD)](docs/BRD.md) — business problem, scope, stakeholders, requirements and success measures.
- [Requirements Traceability Matrix (RTM)](docs/RTM.md) — requirement-to-evidence mapping, UAT scenarios and known delivery gaps.
- [UAT test cases](docs/UAT_TEST_CASES.md) — test IDs, preconditions, steps, expected results and execution status.

## Agile delivery and user stories

See the [Jira-style Agile delivery plan](docs/AGILE_DELIVERY_PLAN.md) for the product goal, personas, prioritized epics, user stories, acceptance criteria, proposed sprint sequence and Definition of Done. This is portfolio planning documentation, not a claim of historical Jira usage or completed Scrum ceremonies.

## License

The original project code in this repository is licensed under the [MIT License](LICENSE). This license does not automatically apply to third-party dependencies, external datasets, trademarks, or other materials that may be referenced; those remain subject to their respective licenses and terms.
