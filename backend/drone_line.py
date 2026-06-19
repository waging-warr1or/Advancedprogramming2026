"""Drone manufacturing production line backend.

Product: compact quadcopter drone with required components:
frame/body, propeller set, landing legs, battery pack, and flight controller CPU.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from collections import Counter, deque
from dataclasses import dataclass, field
from enum import Enum
import random
import uuid


class Quality(Enum):
    OK = "OK"
    DEFECTIVE = "DEFECTIVE"


COMPONENT_NAMES = ["frame", "propellers", "landing_legs", "battery", "flight_controller"]
DISPLAY_NAMES = {
    "frame": "Drone Frame",
    "propellers": "Propeller Set",
    "landing_legs": "Landing Legs",
    "battery": "Battery Pack",
    "flight_controller": "Flight Controller CPU",
}
DEFECT_REASONS = {
    "frame": [
        "Frame crack detected",
        "Frame screw hole outside tolerance",
        "Body shell warped after molding",
    ],
    "propellers": [
        "Propeller blade imbalance",
        "Damaged propeller edge",
        "Wrong propeller orientation detected",
    ],
    "landing_legs": [
        "Landing leg bent",
        "Mounting clip missing",
        "Landing gear height outside tolerance",
    ],
    "battery": [
        "Battery voltage below acceptance limit",
        "Battery connector loose",
        "Battery temperature sensor fault",
    ],
    "flight_controller": [
        "CPU board not responding",
        "Gyroscope calibration failed",
        "Solder bridge detected on controller board",
    ],
}


@dataclass
class Component:
    name: str
    serial: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    quality: Quality = Quality.OK
    defect_reason: str = ""

    @property
    def label(self) -> str:
        return f"{DISPLAY_NAMES.get(self.name, self.name)} #{self.serial}"


@dataclass
class Drone:
    frame: Component | None = None
    propellers: Component | None = None
    landing_legs: Component | None = None
    battery: Component | None = None
    flight_controller: Component | None = None
    serial: str = field(default_factory=lambda: "DRONE-" + str(uuid.uuid4())[:8])
    quality: Quality = Quality.OK
    defect_reason: str = ""

    @property
    def label(self) -> str:
        return f"Drone #{self.serial}"

    def is_complete(self) -> bool:
        return all(getattr(self, name) is not None for name in COMPONENT_NAMES)


class Station(ABC):
    def __init__(self, name: str):
        self.name = name
        self.processed = 0
        self.rejected = 0

    @abstractmethod
    def process(self, item):
        raise NotImplementedError


class ComponentMaker(Station):
    def __init__(self, component_name: str, defect_rate: float = 0.03):
        super().__init__(f"Maker - {DISPLAY_NAMES[component_name]}")
        self.component_name = component_name
        self.defect_rate = defect_rate

    def process(self, item=None) -> Component:
        self.processed += 1
        component = Component(name=self.component_name)
        if random.random() < self.defect_rate:
            component.quality = Quality.DEFECTIVE
            component.defect_reason = random.choice(DEFECT_REASONS[self.component_name])
        return component


class QualityControl(Station):
    def process(self, component: Component) -> Component | None:
        self.processed += 1
        if component.quality is Quality.DEFECTIVE:
            self.rejected += 1
            return None
        return component


class AssemblyStation(Station):
    def __init__(self, defect_rate: float = 0.015):
        super().__init__("Drone Assembly")
        self.defect_rate = defect_rate

    def process(self, parts: dict[str, Component]) -> Drone:
        self.processed += 1
        drone = Drone(**parts)
        if random.random() < self.defect_rate:
            drone.quality = Quality.DEFECTIVE
            drone.defect_reason = random.choice([
                "Battery cable not seated correctly",
                "Propeller motor alignment failed",
                "Flight controller not communicating with ESC",
            ])
        return drone


class FinalInspection(Station):
    def process(self, drone: Drone) -> Drone | None:
        self.processed += 1
        if not drone.is_complete():
            self.rejected += 1
            drone.quality = Quality.DEFECTIVE
            drone.defect_reason = "Missing drone component before packaging"
            return None
        if drone.quality is Quality.DEFECTIVE:
            self.rejected += 1
            return None
        return drone


class Packaging(Station):
    def process(self, drone: Drone) -> Drone:
        self.processed += 1
        return drone


class ProductionLine:
    def __init__(self, target: int = 1000, seed: int | None = None, defect_rate: float = 0.03):
        if seed is not None:
            random.seed(seed)
        self.target = target
        self.running = False
        self.makers = {name: ComponentMaker(name, defect_rate=defect_rate) for name in COMPONENT_NAMES}
        self.qc = {name: QualityControl(f"QC - {DISPLAY_NAMES[name]}") for name in COMPONENT_NAMES}
        self.bins = {name: deque() for name in COMPONENT_NAMES}
        self.assembly = AssemblyStation()
        self.final_inspection = FinalInspection("Final QC")
        self.packaging = Packaging("Packaging")
        self.shipped: list[Drone] = []
        self.rejected_reasons = Counter()
        self.reject_events: list[dict[str, str]] = []
        self.total_parts_started = 0
        self.machine_state = "Standby"
        self.battery_temperature = 33.0
        self.last_error = ""
        self.defect_rate = defect_rate

    def start(self):
        self.running = True
        self.machine_state = "Productive"

    def stop(self):
        self.running = False
        self.machine_state = "Standby"

    def reset(self):
        self.__init__(target=self.target, defect_rate=self.defect_rate)

    def record_reject(self, item: str, station: str, reason: str):
        event = {"item": item, "station": station, "reason": reason}
        self.reject_events.append(event)
        self.rejected_reasons[reason] += 1

    def tick(self):
        if not self.running:
            self.machine_state = "Standby"
            return self.snapshot()
        if len(self.shipped) >= self.target:
            self.stop()
            return self.snapshot()

        self.machine_state = random.choices(
            ["Productive", "Standby", "Unscheduled Downtime"],
            weights=[0.96, 0.035, 0.005],
        )[0]
        if self.machine_state == "Unscheduled Downtime":
            self.last_error = "Motor test bench stopped unexpectedly"
            self.battery_temperature -= 0.15
            self.record_reject("Machine", "Line Controller", self.last_error)
            return self.snapshot()

        self.last_error = ""
        self.battery_temperature += random.uniform(-0.2, 0.35)

        for name in COMPONENT_NAMES:
            component = self.makers[name].process()
            self.total_parts_started += 1
            inspected = self.qc[name].process(component)
            if inspected is None:
                self.record_reject(component.label, f"QC - {DISPLAY_NAMES[name]}", component.defect_reason)
            else:
                self.bins[name].append(inspected)

        if all(len(self.bins[name]) > 0 for name in COMPONENT_NAMES):
            parts = {name: self.bins[name].popleft() for name in COMPONENT_NAMES}
            drone = self.assembly.process(parts)
            passed = self.final_inspection.process(drone)
            if passed is None:
                self.record_reject(drone.label, "Final QC", drone.defect_reason)
            else:
                self.shipped.append(self.packaging.process(passed))

        return self.snapshot()

    def run(self, target: int | None = None, max_ticks: int = 500):
        if target is not None:
            self.target = target
        self.start()
        ticks = 0
        while self.running and len(self.shipped) < self.target and ticks < max_ticks:
            self.tick()
            ticks += 1
        self.stop()
        return self.report()

    def snapshot(self):
        return {
            "running": self.running,
            "target": self.target,
            "state": self.machine_state,
            "battery_temperature": round(self.battery_temperature, 2),
            "parts_started": self.total_parts_started,
            "parts_produced": len(self.shipped),
            "bins": {name: len(self.bins[name]) for name in COMPONENT_NAMES},
            "qc_rejected": {name: self.qc[name].rejected for name in COMPONENT_NAMES},
            "final_rejected": self.final_inspection.rejected,
            "rejected_reasons": dict(self.rejected_reasons),
            "reject_events": list(self.reject_events),
            "last_error": self.last_error,
        }

    def report(self):
        snapshot = self.snapshot()
        good = snapshot["parts_produced"]
        started = max(1, snapshot["parts_started"])
        snapshot["quality_yield_percent"] = round((good * len(COMPONENT_NAMES) / started) * 100, 2)
        return snapshot


if __name__ == "__main__":
    line = ProductionLine(target=1000, seed=42)
    print(line.run())
