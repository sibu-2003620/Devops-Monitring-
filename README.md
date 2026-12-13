# OpsPulse — DevOps Monitoring Project

A beginner-friendly DevOps monitoring dashboard that demonstrates system metrics, service health checks, threshold alerts, Prometheus metrics scraping, and Grafana visualization.

## Technology stack
- Python + Flask: monitoring web application and REST endpoints
- psutil: CPU, memory, disk and process uptime metrics
- Prometheus client: exports metrics at `/metrics`
- Prometheus: scrapes and stores time-series metrics
- Grafana: visualizes metrics
- Docker + Docker Compose: containerized deployment

## Features
1. Live CPU, memory and disk utilization dashboard
2. Application uptime monitoring
3. Health endpoint (`/api/health`)
4. Recent system event log
5. Configurable warning thresholds through environment variables
6. Prometheus-compatible metrics endpoint (`/metrics`)
7. Docker Compose setup for app + Prometheus + Grafana
8. Pre-provisioned Prometheus datasource and Grafana dashboard

## Option A — Run locally on Windows / VS Code
1. Install Python 3.10 or newer.
2. Extract the ZIP and open `DevOps_Monitoring_Project` in VS Code.
3. Open Terminal:
   ```powershell
   py -m venv venv
   .\\venv\\Scripts\\activate
   pip install -r requirements.txt
   python app.py
   ```
4. Open `http://127.0.0.1:5000`.

## Option B — Run the complete DevOps stack with Docker
Install Docker Desktop and start it. From the project folder, run:
```bash
docker compose up --build -d
```
Open:
- App dashboard: http://localhost:5000
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3000

Grafana demo login:
- Username: `admin`
- Password: `admin123`

Change the demo Grafana password before using this stack outside a local learning environment.

Stop the stack:
```bash
docker compose down
```
Stop and remove Grafana's persisted volume too:
```bash
docker compose down -v
```

## API endpoints
| Endpoint | Method | Purpose |
|---|---|---|
| `/` | GET | Monitoring dashboard |
| `/api/metrics` | GET | Current system metrics as JSON |
| `/api/health` | GET | Service health check |
| `/api/events` | GET | Recent monitoring events |
| `/metrics` | GET | Prometheus metrics exposition |

## Prometheus metric names
- `system_cpu_percent`
- `system_memory_percent`
- `system_disk_percent`
- `application_uptime_seconds`
- `dashboard_api_requests_total`
- `monitor_alerts_total`

## Project structure
```text
DevOps_Monitoring_Project/
├── app.py
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── README.md
├── templates/
│   └── index.html
├── static/
│   ├── style.css
│   └── app.js
├── prometheus/
│   └── prometheus.yml
└── grafana/
    └── provisioning/
        ├── datasources/datasource.yml
        └── dashboards/
            ├── dashboard.yml
            └── opspulse-dashboard.json
```

## Testing checklist
- [ ] Run locally and open the dashboard.
- [ ] Confirm CPU, memory, disk and uptime values update.
- [ ] Open `/api/health` and confirm status is `ok`.
- [ ] Open `/metrics` and find `system_cpu_percent`.
- [ ] Run Docker Compose and confirm all three web interfaces open.
- [ ] In Prometheus, open Status → Targets and confirm `opspulse` is UP.
- [ ] In Grafana, open the provisioned OpsPulse dashboard.

## Academic explanation
The Flask application collects host resource metrics using psutil. It exposes the metrics in Prometheus format. Prometheus periodically scrapes the endpoint and stores time-series values. Grafana connects to Prometheus as a data source and displays the values in a dashboard. The application also evaluates threshold conditions and records warning events in its in-memory event list.

## Limitations and next steps
This is a local academic demonstration. The event log is held in memory and resets when the app restarts. For production, add persistent logs, authentication, TLS, alert routing (for example Alertmanager/email), container and host-specific monitoring, secure secrets, access controls, and tests. When run in Docker, psutil reports metrics for the app container environment; use a dedicated host exporter such as node_exporter for full host monitoring.
