# Drone Production Line Project

This project simulates a drone manufacturing production line for Advanced Programming.
It follows the lecture idea of separating backend logic, HMI/frontend, telemetry, database, and dashboard.

## Product

The product is a compact drone made from five components:

1. Drone frame/body
2. Propeller set
3. Landing legs
4. Battery pack
5. Flight controller / CPU

The line also includes final quality control and packaging.

## Files

- `backend/drone_line.py` - backend production line logic using dataclasses, Enum, stations, QC, assembly, final inspection, packaging.
- `desktop_hmi/hmi.py` - Tkinter HMI with counters, controls, pipeline diagram, alarm bar, and rejection log.
- `hmi.py` - simple launcher for the HMI.
- `telemetry/producer.py` - sends drone line telemetry to InfluxDB for Grafana.
- `docker-compose.yml` - starts InfluxDB and Grafana.
- `website/index.html` - simple project website for GitHub Pages.
- `docs/Drone_Production_Line_Final_Project.pdf` - documentation report.

## Run the HMI

```powershell
C:\Users\Tayma\AppData\Local\Programs\Python\Python312\python.exe hmi.py
```

Or double click:

```text
run_hmi.bat
```

## Run InfluxDB and Grafana

```powershell
docker compose up -d
C:\Users\Tayma\AppData\Local\Programs\Python\Python312\python.exe telemetry/producer.py
```

Grafana: http://localhost:3000

Login:

```text
admin / admin
```

Add InfluxDB data source:

- URL: `http://influxdb:8086`
- Query language: Flux
- Organization: `lecture`
- Token: `my-super-secret-token`
- Bucket: `factory`

## Run tests

```powershell
C:\Users\Tayma\AppData\Local\Programs\Python\Python312\python.exe -m pytest
```


## Current HMI Settings

- Production target: 1000 successful drones
- HMI refresh speed: 1.1 seconds per simulation tick
- Defect probability remains low to make production stable during demonstrations.

## Portfolio Website

The `portfolio_website` folder contains a Solid-State-style project page that can be copied into the GitHub Pages repository. Add a link to `drone-production-line.html` from `index.html`, then commit and push.

## CMMS Maintenance UI

Run the optional maintenance dashboard with:

```powershell
python cmms/app.py
```

Open: `http://127.0.0.1:5050`


## Grafana Dashboard

A prebuilt dashboard is included in `grafana/dashboards/drone-production-dashboard.json` and is automatically loaded through Grafana provisioning. See `GRAFANA_DASHBOARD_SETUP.md`.
