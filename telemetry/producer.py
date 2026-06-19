"""Live telemetry producer for InfluxDB/Grafana.
Run after docker compose up -d.

This script sends simulated drone production telemetry to InfluxDB.
Grafana reads the same bucket and displays the prebuilt dashboard.
"""
import math
import random
import time
from datetime import datetime, timezone

from influxdb_client import InfluxDBClient, Point
from influxdb_client.client.write_api import SYNCHRONOUS

URL = "http://localhost:8086"
TOKEN = "my-token"
ORG = "factory"
BUCKET = "drone_data"

client = InfluxDBClient(url=URL, token=TOKEN, org=ORG)
write = client.write_api(write_options=SYNCHRONOUS)

states = ["Productive", "Standby", "Unscheduled Downtime", "Maintenance"]
t = 0
drones_total = 0
defects_total = 0

print("Sending drone production data to InfluxDB. Ctrl+C to stop.")

try:
    while True:
        state = random.choices(states, weights=[0.84, 0.09, 0.04, 0.03])[0]

        battery_temperature = 33 + 3 * math.sin(t / 12) + random.uniform(-0.25, 0.35)

        if state == "Productive" and random.random() < 0.55:
            drones_total += 1

        if random.random() < 0.035:
            defects_total += 1

        point = (
            Point("drone_machine")
            .tag("line", "A")
            .field("battery_temperature", float(battery_temperature))
            .field("drones_total", int(drones_total))
            .field("defects_total", int(defects_total))
            .field("state", state)
            .time(datetime.now(timezone.utc))
        )

        write.write(bucket=BUCKET, org=ORG, record=point)

        print(
            f"t={t:4d} temp={battery_temperature:5.2f} "
            f"drones={drones_total} defects={defects_total} state={state}"
        )

        t += 1
        time.sleep(1)

except KeyboardInterrupt:
    print("Stopped.")

finally:
    client.close()
