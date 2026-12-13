import os
import time
import logging
from datetime import datetime, timezone
from collections import deque
from flask import Flask, jsonify, render_template
import psutil
from prometheus_client import Gauge, Counter, generate_latest, CONTENT_TYPE_LATEST

APP_NAME = os.getenv("APP_NAME", "DevOps Monitoring Dashboard")
CPU_WARNING = float(os.getenv("CPU_WARNING", "80"))
MEMORY_WARNING = float(os.getenv("MEMORY_WARNING", "85"))
DISK_WARNING = float(os.getenv("DISK_WARNING", "90"))
START_TIME = time.time()

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("devops-monitor")

app = Flask(__name__)
cpu_gauge = Gauge("system_cpu_percent", "System CPU usage percentage")
memory_gauge = Gauge("system_memory_percent", "System memory usage percentage")
disk_gauge = Gauge("system_disk_percent", "Root filesystem disk usage percentage")
uptime_gauge = Gauge("application_uptime_seconds", "Application uptime in seconds")
requests_counter = Counter("dashboard_api_requests_total", "Dashboard API requests", ["endpoint"])
alerts_counter = Counter("monitor_alerts_total", "Number of threshold alerts", ["metric"])

events = deque(maxlen=30)
last_alert = {}

def record_event(level, message):
    events.appendleft({
        "time": datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M:%S"),
        "level": level,
        "message": message
    })

def get_metrics():
    cpu = psutil.cpu_percent(interval=0.15)
    memory = psutil.virtual_memory().percent
    disk = psutil.disk_usage(os.path.abspath(os.sep)).percent
    uptime = int(time.time() - START_TIME)

    cpu_gauge.set(cpu)
    memory_gauge.set(memory)
    disk_gauge.set(disk)
    uptime_gauge.set(uptime)

    checks = [
        ("CPU", cpu, CPU_WARNING, "%"),
        ("Memory", memory, MEMORY_WARNING, "%"),
        ("Disk", disk, DISK_WARNING, "%")
    ]
    alerts = []
    for name, value, threshold, unit in checks:
        if value >= threshold:
            message = f"{name} usage is {value:.1f}{unit} (threshold {threshold:.1f}{unit})"
            alerts.append(message)
            key = name
            if time.time() - last_alert.get(key, 0) > 60:
                record_event("WARNING", message)
                alerts_counter.labels(metric=name.lower()).inc()
                last_alert[key] = time.time()

    if not alerts:
        record_event("INFO", "System metrics checked — all monitored thresholds are normal.")

    return {
        "cpu": round(cpu, 1),
        "memory": round(memory, 1),
        "disk": round(disk, 1),
        "uptime": uptime,
        "status": "Warning" if alerts else "Healthy",
        "alerts": alerts,
        "timestamp": datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S")
    }

@app.route("/")
def index():
    return render_template("index.html", app_name=APP_NAME)

@app.route("/api/metrics")
def api_metrics():
    requests_counter.labels(endpoint="/api/metrics").inc()
    return jsonify(get_metrics())

@app.route("/api/health")
def health():
    requests_counter.labels(endpoint="/api/health").inc()
    return jsonify({"status": "ok", "service": "devops-monitor", "timestamp": datetime.now(timezone.utc).isoformat()})

@app.route("/api/events")
def api_events():
    requests_counter.labels(endpoint="/api/events").inc()
    # Refresh metrics so the event log and dashboard stay current.
    get_metrics()
    return jsonify(list(events))

@app.route("/metrics")
def prometheus_metrics():
    get_metrics()
    return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}

if __name__ == "__main__":
    record_event("INFO", "Monitoring application started.")
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=False)
