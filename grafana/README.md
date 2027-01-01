# Grafana

Grafana provides **dashboards** over Prometheus (and optional datasources). It is part of the base stack.

## Config

- **Provisioning:** `grafana/provisioning/` — datasources and dashboard providers.
- **Dashboards:** `grafana/dashboards/` — JSON dashboards (e.g. netops-stack metrics, gNMIc).

## Deploy

Started with the base compose. Open http://localhost:3000 on the host and log in as `admin` with the `GRAFANA_ADMIN_PASSWORD` from `.env`. The port is published on `127.0.0.1` only; see [Network access](../README.md#network-access). Then add or import dashboards; provisioning may auto-load datasources and dashboards from the repo.

## Related

- [Prometheus](../prometheus/README.md) — Primary metrics source.
- [ClickHouse](../clickhouse/README.md) — Optional datasource for logs/metrics when using ClickStack.
