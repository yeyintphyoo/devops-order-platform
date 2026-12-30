# Historical Docker Compose and transactional outbox reliability baseline

**Milestone:** Step 3S.23.17 · [commit `dfde702`](https://github.com/yeyintphyoo/devops-order-platform/commit/dfde702)

This note preserves the useful historical information from the earlier README. It describes the original Compose reliability laboratory, not the current Kubernetes deployment. Later acceptance records supersede its roadmap and runtime status. Confirm the current environment before running any commands.

## Implemented results

- FastAPI, PostgreSQL, SQLAlchemy, product and health endpoints; Redis and RabbitMQ integration.
- Three Alembic migrations for orders/outbox events, event claiming/retry and processed events.
- Outbox event claiming/retry, publisher, consumer implementation and processed-event tracking.
- Docker Compose with read-only root filesystem, dropped capabilities, no-new-privileges, health checks and environment-based credentials.
- Application metrics, Grafana application dashboard and SMTP firing/recovery notifications for HTTP 5xx and backend-down exercises.
- Dedicated PostgreSQL outbox exporter, Grafana outbox dashboard, five Prometheus reliability alerts and passing synthetic rule tests.
- 65 Python tests passed in the recorded run; development dependency lockfile repaired, Git exclusions reviewed and feature commit synchronized with `origin/main`.

The original commit was reported as 23 files changed, 2,753 insertions and 11 deletions. The historical staged-filename check was not a comprehensive secret or Git-history scan.

## Preserved event-reliability experiment

The original Compose consumer was **intentionally stopped** at this milestone. These values are historical test observations; they are not measurements of the later Kubernetes environment.

| Item | Recorded value |
|---|---:|
| `order.events.queue` ready | 4 |
| `order.events.retry.queue` ready | 0 |
| `order.events.dlq` ready | 1 |
| `order.events.step3s20.crash.queue` ready | 0 |
| Consumers / unacknowledged messages | 0 / 0 |
| Outbox records / published records | 4 / 4 |
| Pending / retry-pending / expired leases | 0 / 0 / 0 |

Do not consume, purge or delete these messages merely to reproduce this milestone. Do not start the old consumer without checking the current lab status and obtaining appropriate authorization. The transactional outbox and processed-event tracking are reliability mechanisms, not an exactly-once guarantee.

## Application API and observability

Previously documented endpoints included:

- `GET /health/live`, `GET /health/ready`, `GET /metrics`
- `GET /products`, `GET /products/{product_id}`
- `POST /products`, `PATCH /products/{product_id}/stock`

Consult the running OpenAPI schema for the current API and order endpoints. The temporary `GET /_test/500` failure-testing endpoint deliberately returned 500 in the local lab; never expose it publicly.

Original Compose monitoring mappings were the local API on port 8000, Prometheus on 9090 and Grafana on 3000. These were historical examples; confirm the current port bindings.

### Prometheus references

- Configuration: `prometheus/prometheus.yml`
- Rules: `prometheus/alerts/outbox-alerts.yml`
- Synthetic tests: `prometheus/tests/outbox-alerts.test.yml`

Historical application configuration used a 15-second scrape interval. Example expressions:

```promql
sum(rate(http_requests_total[5m]))
sum(rate(http_requests_total{status=~"5xx"}[5m]))
up{job="order-platform-backend"}
up{job="order-platform-outbox"}
order_platform_outbox_exporter_db_up
```

Availability and labels depend on current instrumentation. A successful scrape alone does not prove business service health.

### Grafana application and outbox dashboards

The Application Monitoring dashboard covered request rate, 5xx responses, backend availability and request rate by endpoint. The Transactional Outbox dashboard contained ten reliability and exporter-health panels. Provisioning/export of that dashboard into Git was not verified at the original commit.

| Grafana alert | Historical controlled exercise | Result |
|---|---|---|
| Alert_Backend_5xx | Trigger then stop temporary HTTP 500 responses | Firing and recovery SMTP notifications verified |
| Alert_Backend_Down | Controlled backend stop/restart | DOWN/UP and firing/recovery notifications verified |

| Prometheus rule | Purpose |
|---|---|
| OutboxBacklogAging | Aging unpublished outbox backlog |
| OutboxExpiredLeases | Expired event leases |
| OutboxExporterDatabaseDown | Exporter database reachability |
| OutboxExporterDown | Exporter scrape failure |
| OutboxMetricsStale | Stale outbox metrics |

Five synthetic alert-rule tests passed; configuration validation also passed. At the recorded verification, the exporter database-up and scrape-up values were 1 and all five rules were inactive. Synthetic tests did not prove live notification delivery for every outbox rule.

## Exporter permissions and configuration

The original dedicated `outbox_monitor` PostgreSQL role had `CONNECT` on `orders_db`, `USAGE` on the `public` schema and `SELECT` on `public.outbox_events`. It had no INSERT, UPDATE, DELETE or TRUNCATE privileges on that table.

The local `.env.outbox-exporter` was Git-ignored and permissions were set to 600. The original Compose configuration used environment variables including `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` and `GRAFANA_SMTP_PASSWORD`. RabbitMQ and exporter credentials also needed matching configuration. Keep all real values private; inspect the current Compose file and environment templates instead of assuming the historical configuration is complete.

Three experimental Dockerfiles were intentionally untracked at the time:

- `backend/Dockerfile.multistage-test`
- `backend/Dockerfile.runtime-test`
- `backend/Dockerfile.security-test`

Their current presence is not asserted.

## Historical validation commands

Run only with the appropriate installed tools and an isolated test environment. Confirm fixtures cannot mutate the accepted PostgreSQL or RabbitMQ state.

```bash
python -m pytest -q
promtool check config prometheus/prometheus.yml
promtool test rules prometheus/tests/outbox-alerts.test.yml
```

For a fresh disposable Compose environment only, configure its required variables, then use the documented Compose commands:

```bash
docker compose config --quiet
docker compose up -d --build
docker compose ps
```

For an existing reliability lab, inspect current services before starting anything. Preserve PostgreSQL, Prometheus and Grafana storage. Do not run `docker compose down -v`, blindly remove orphans, purge queues or reset state.

## Historical milestone and successor work

The original README ended with Jenkins CI, NGINX, OpenTelemetry, Kubernetes and AWS as future work. Later project milestones implemented GitHub Actions delivery, NGINX, observability infrastructure, and local Kubernetes and Argo CD acceptance. AWS Terraform foundation and VPC source delivery have also progressed. Refer to the [current project README](../../README.md), [migration portfolio](DevOps_Order_Platform_Migration_Portfolio.md) and published acceptance records for the updated status.

This is a historical learning and safety record, not a current operational inventory or production-readiness certification.
