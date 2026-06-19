# Grafana Dashboard Setup

This project now includes an automatic Grafana dashboard.

## Fresh start recommended

If old Docker containers/volumes were created before this dashboard existed, run:

```powershell
docker compose down -v
docker rm -f influxdb grafana
```

Then start again:

```powershell
docker compose up -d
```

## Start live data

In another terminal, run:

```powershell
C:\Users\Tayma\AppData\Local\Programs\Python\Python312\python.exe telemetry\producer.py
```

## Open Grafana

Open:

```text
http://localhost:3000
```

Login:

```text
admin
admin
```

Go to:

```text
Dashboards → Drone Factory → Drone Production Line Dashboard
```

## Included panels

- Total drones produced
- Total defects
- Battery temperature
- Current machine state
- Battery temperature trend
- Drone production over time
- Defect count over time
- Machine state timeline
