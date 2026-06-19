"""Optional CMMS dashboard for the Drone Production Line.

This is a small maintenance UI. It is intentionally separate from the production HMI:
- HMI: operator controls production.
- CMMS: maintenance view for health, alerts, and work orders.

Run:
    python cmms/app.py
Open:
    http://127.0.0.1:5050
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
import json
import random

from flask import Flask, redirect, render_template, request, url_for

ROOT = Path(__file__).resolve().parent
DATA_FILE = ROOT / "work_orders.json"

app = Flask(__name__)


@dataclass
class WorkOrder:
    id: int
    asset: str
    issue: str
    priority: str
    status: str
    created: str


def load_orders() -> list[dict]:
    if not DATA_FILE.exists():
        default = [
            WorkOrder(1, "Battery station", "Inspect cooling fan after high temperature trend", "Medium", "Open", datetime.now().strftime("%Y-%m-%d %H:%M")),
            WorkOrder(2, "Final QC bench", "Clean camera lens and verify alignment", "Low", "Open", datetime.now().strftime("%Y-%m-%d %H:%M")),
        ]
        save_orders([asdict(order) for order in default])
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))


def save_orders(orders: list[dict]) -> None:
    DATA_FILE.write_text(json.dumps(orders, indent=2), encoding="utf-8")


def machine_health() -> dict:
    """Simple maintenance indicators.

    In a real system, these values would come from InfluxDB/Grafana telemetry.
    Here they are simulated so the CMMS can run even during a presentation.
    """
    battery_temp = round(random.uniform(33.0, 42.0), 1)
    defect_rate = round(random.uniform(1.0, 4.5), 2)
    runtime_hours = round(random.uniform(16.0, 95.0), 1)
    cooling_load = round(random.uniform(15.0, 75.0), 1)

    if battery_temp > 40 or defect_rate > 4:
        status = "Attention"
    else:
        status = "Healthy"

    return {
        "status": status,
        "battery_temp": battery_temp,
        "defect_rate": defect_rate,
        "runtime_hours": runtime_hours,
        "cooling_load": cooling_load,
    }


@app.route("/")
def index():
    return render_template("index.html", health=machine_health(), orders=load_orders())


@app.route("/add", methods=["POST"])
def add_order():
    orders = load_orders()
    next_id = max([order["id"] for order in orders], default=0) + 1
    orders.append({
        "id": next_id,
        "asset": request.form.get("asset", "Drone line"),
        "issue": request.form.get("issue", "Maintenance inspection"),
        "priority": request.form.get("priority", "Low"),
        "status": "Open",
        "created": datetime.now().strftime("%Y-%m-%d %H:%M"),
    })
    save_orders(orders)
    return redirect(url_for("index"))


@app.route("/close/<int:order_id>")
def close_order(order_id: int):
    orders = load_orders()
    for order in orders:
        if order["id"] == order_id:
            order["status"] = "Closed"
    save_orders(orders)
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True, port=5050)
