# netops-stack

Copyright (c) 2026 Cisco and/or its affiliates. See [LICENSE](LICENSE) and [NOTICE](NOTICE).

Deploy netops-stack via Docker Compose on a single container host.

## Docker Compose Deployment
```bash
git clone https://github.com/pamosima/netops-stack.git
cd netops-stack
cp .env.example .env   # set GRAFANA_ADMIN_PASSWORD
docker compose -f compose.yaml -f compose-clickstack.yaml up -d
```
(See [README.md](README.md) for overlay options; set `NETOPS_STACK_HOST` in `.env`.)

### Upgrading to v1.4.0

This release changes defaults:

1. **Grafana password:** set `GRAFANA_ADMIN_PASSWORD` in `.env`. Compose stops with an error if it is missing. If you kept Grafana's data in a volume, the variable does not change the existing password; run `docker compose exec grafana grafana cli admin reset-admin-password <new-password>`.
2. **Ports:** web UIs and internal ports are published on `127.0.0.1` only. Use an SSH tunnel, or set `NETOPS_BIND_ADDRESS` and a firewall. Syslog and flow ports are unchanged.
3. **MCP servers in Docker:** on Linux, connect them to the stack's network. See [README.md](README.md#mcp-integration) and [netops-mcp-server/README.md](netops-mcp-server/README.md#connect-to-netops-stack-on-the-same-host).
4. **ClickHouse:** logins without a password work only from localhost and the stack's Docker network. The `mcp_reader` user is now limited to reading the `default` database. This also fixes v1.3.x, where ClickHouse does not start with the current ClickStack image because of the unknown setting `disabled_functions`.

Recreate the containers afterwards with the same `-f` options you use to start the stack, plus `up -d --force-recreate`.

### Configuration
You can customize the deployment by modifying the compose files before starting the stack.
You can find the configuration files for each component in the following directories:
- gNMIc ingestor: `gnmic/`
- gNMIc emitter: `gnmic/`
- NATS: `nats/`
- Prometheus: `prometheus/`
- Grafana: `grafana/`
