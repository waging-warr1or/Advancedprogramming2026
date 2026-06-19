import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1] / "backend"))
from drone_line import COMPONENT_NAMES, Drone, ProductionLine


def test_drone_has_five_components():
    assert COMPONENT_NAMES == ["frame", "propellers", "landing_legs", "battery", "flight_controller"]


def test_empty_drone_is_not_complete():
    assert Drone().is_complete() is False


def test_line_produces_target_with_no_defects():
    line = ProductionLine(target=3, seed=42, defect_rate=0.0)
    report = line.run(max_ticks=50)
    assert report["parts_produced"] == 3
    assert report["final_rejected"] == 0


def test_high_defect_rate_creates_rejects():
    line = ProductionLine(target=1, seed=1, defect_rate=1.0)
    line.start()
    for _ in range(3):
        line.tick()
    assert len(line.snapshot()["reject_events"]) > 0
