"""Desktop HMI for the Drone Production Line.

Run with: python hmi.py
The layout is intentionally similar to an industrial training HMI: dark panel,
counters, alarms, production pipeline, and rejection log.
"""
from __future__ import annotations

import sys
import tkinter as tk
from pathlib import Path
from tkinter import ttk

sys.path.append(str(Path(__file__).resolve().parents[1] / "backend"))
from drone_line import COMPONENT_NAMES, DISPLAY_NAMES, ProductionLine

BG = "#0e1b2a"
PANEL = "#223149"
PANEL2 = "#1a2638"
ACCENT = "#00e5ff"
GREEN = "#22c55e"
RED = "#ef4444"
ORANGE = "#ff9f43"
TEXT = "#b9d7ff"


class DroneHMI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Drone Production Line - HMI")
        self.geometry("1120x900")
        self.configure(bg=BG)
        self.resizable(True, True)
        self.line = ProductionLine(target=1000, seed=42)
        self.cooling_on = False
        self.active_pipeline_step = -1
        self.pipeline_steps = []
        for part in COMPONENT_NAMES:
            self.pipeline_steps.extend([f"MAKE_{part}", f"QC_{part}", f"BIN_{part}"])
        self.pipeline_steps.extend(["ASSEMBLY", "FINAL_QC", "PACK", "SHIP"])
        self.make_ui()
        self.after(1100, self.loop)

    def make_ui(self):
        title = tk.Label(
            self,
            text="DRONE PRODUCTION LINE - HMI",
            bg="#071422",
            fg=ACCENT,
            font=("Consolas", 18, "bold"),
            pady=14,
        )
        title.pack(fill="x")

        top = tk.Frame(self, bg=BG)
        top.pack(fill="x", padx=26, pady=16)

        self.count_card(top, "Assembled Drones", "0", GREEN, 0)
        self.count_card(top, "Total Rejects", "0", RED, 1)

        buttons = tk.Frame(top, bg=BG)
        buttons.grid(row=0, column=2, padx=35, sticky="n")
        tk.Button(buttons, text="▶  START", command=self.start_line, bg=GREEN, fg="#071422",
                  font=("Consolas", 12, "bold"), width=18, height=2, bd=0).pack(pady=3)
        tk.Button(buttons, text="■  STOP", command=self.stop_line, bg="#e11d48", fg="#071422",
                  font=("Consolas", 12, "bold"), width=18, height=2, bd=0).pack(pady=3)
        tk.Button(buttons, text="↺  RESET", command=self.reset_line, bg="#60a5fa", fg="#071422",
                  font=("Consolas", 12, "bold"), width=18, height=2, bd=0).pack(pady=3)

        state_frame = tk.Frame(self, bg=BG)
        state_frame.pack(fill="x", padx=28, pady=(0, 10))
        self.state_lamp = tk.Label(state_frame, text="■ Idle", fg=ORANGE, bg=BG, font=("Consolas", 11))
        self.state_lamp.pack(side="left")
        self.target_lamp = tk.Label(state_frame, text="Target: 1000 drones", fg=ACCENT, bg=BG, font=("Consolas", 11, "bold"))
        self.target_lamp.pack(side="right")

        tk.Label(self, text="BATTERY TEMPERATURE CONTROL  (PID SIMULATION)", bg=BG, fg=TEXT,
                 font=("Consolas", 10, "bold")).pack(anchor="w", padx=28)
        controls = tk.Frame(self, bg=BG)
        controls.pack(fill="x", padx=26, pady=8)
        self.temp_box = self.metric_box(controls, "BATTERY TEMP", "-", "SP: 35.0 C   |   FAULT > 45 C", 0)
        self.cooling_box = self.metric_box(controls, "COOLING OUTPUT", "-", "-", 1)
        self.controller_box = self.metric_box(controls, "CONTROLLER", "-", "PID SIM", 2)
        manual = tk.Frame(controls, bg=BG)
        manual.grid(row=0, column=3, padx=16)
        tk.Label(manual, text="MANUAL CONTROL", bg=BG, fg=TEXT, font=("Consolas", 10)).pack()
        self.cooling_btn = tk.Button(manual, text="●  COOLING ON", command=self.toggle_cooling, bg=GREEN,
                                     fg="#071422", font=("Consolas", 11, "bold"), width=17, bd=0)
        self.cooling_btn.pack(pady=8)

        alarm_bar = tk.Frame(self, bg=PANEL, height=42)
        alarm_bar.pack(fill="x", padx=26, pady=4)
        self.alarm_label = tk.Label(alarm_bar, text="■ SYSTEM: IDLE", bg=PANEL, fg=TEXT,
                                    font=("Consolas", 10, "bold"))
        self.alarm_label.pack(side="left", padx=22)
        tk.Button(alarm_bar, text="RESET ALARM", bg="#ffb86b", fg=PANEL2, bd=0,
                  command=self.reset_alarm, font=("Consolas", 9, "bold")).pack(side="right", padx=12, pady=7)

        tk.Label(self, text="PRODUCTION PIPELINE", bg=BG, fg=TEXT, font=("Consolas", 10, "bold")).pack(anchor="w", padx=28, pady=(8, 2))
        self.canvas = tk.Canvas(self, bg=PANEL, highlightthickness=0, height=270)
        self.canvas.pack(fill="x", padx=26, pady=4)
        self.draw_pipeline()

        sep = tk.Frame(self, height=2, bg=ACCENT)
        sep.pack(fill="x", pady=8)

        tk.Label(self, text="REJECTION LOG", bg=BG, fg=TEXT, font=("Consolas", 10, "bold")).pack(anchor="w", padx=28)
        table_frame = tk.Frame(self, bg=BG)
        table_frame.pack(fill="both", expand=True, padx=26, pady=4)
        style = ttk.Style(self)
        style.theme_use("default")
        style.configure("Treeview", background=PANEL, foreground=TEXT, fieldbackground=PANEL,
                        rowheight=26, bordercolor=PANEL, font=("Consolas", 9))
        style.configure("Treeview.Heading", background=BG, foreground=ACCENT, font=("Consolas", 9, "bold"))
        self.tree = ttk.Treeview(table_frame, columns=("item", "station", "reason"), show="headings", height=12)
        self.tree.heading("item", text="Item")
        self.tree.heading("station", text="Station")
        self.tree.heading("reason", text="Reason")
        self.tree.column("item", width=250, anchor="w")
        self.tree.column("station", width=250, anchor="w")
        self.tree.column("reason", width=540, anchor="w")
        self.tree.pack(fill="both", expand=True)

    def count_card(self, parent, title, value, color, col):
        frame = tk.Frame(parent, bg=PANEL, width=200, height=110)
        frame.grid(row=0, column=col, padx=10)
        frame.grid_propagate(False)
        tk.Label(frame, text=title, bg=PANEL, fg=TEXT, font=("Consolas", 9)).pack(pady=(18, 4))
        label = tk.Label(frame, text=value, bg=PANEL, fg=color, font=("Consolas", 26, "bold"))
        label.pack()
        if "Assembled" in title:
            self.assembled_label = label
        else:
            self.reject_label = label

    def metric_box(self, parent, title, value, sub, col):
        frame = tk.Frame(parent, bg=PANEL, width=250 if col == 0 else 175, height=105)
        frame.grid(row=0, column=col, padx=8)
        frame.grid_propagate(False)
        tk.Label(frame, text=title, bg=PANEL, fg=TEXT, font=("Consolas", 9)).pack(pady=(14, 6))
        val = tk.Label(frame, text=value, bg=PANEL, fg=TEXT, font=("Consolas", 18, "bold"))
        val.pack()
        tk.Label(frame, text=sub, bg=PANEL, fg=TEXT, font=("Consolas", 8)).pack(pady=(9, 0))
        return val

    def draw_box(self, x, y, text, step_key=None):
        active_key = None
        if 0 <= self.active_pipeline_step < len(self.pipeline_steps):
            active_key = self.pipeline_steps[self.active_pipeline_step]

        is_active = step_key is not None and step_key == active_key
        fill = "#315a7d" if is_active else PANEL2
        outline = ACCENT if is_active else "#8ba6c7"
        width = 3 if is_active else 1
        self.canvas.create_rectangle(x, y, x + 100, y + 38, outline=outline, fill=fill, width=width)
        self.canvas.create_text(x + 50, y + 19, text=text, fill=ACCENT if is_active else TEXT, font=("Consolas", 8, "bold" if is_active else "normal"), justify="center")

    def draw_arrow(self, x1, y1, x2, y2):
        self.canvas.create_line(x1, y1, x2, y2, fill="#8ba6c7", arrow=tk.LAST)

    def draw_pipeline(self):
        self.canvas.delete("all")
        rows = [
            ("FRAME", 25),
            ("PROPS", 70),
            ("LEGS", 115),
            ("BATTERY", 160),
            ("CPU", 205),
        ]
        key_names = ["frame", "propellers", "landing_legs", "battery", "flight_controller"]
        for (name, y), key in zip(rows, key_names):
            self.draw_box(35, y, f"MAKE\n{name}", f"MAKE_{key}")
            self.draw_box(160, y, f"QC\n{name}", f"QC_{key}")
            self.draw_box(285, y, f"BIN\n{name}", f"BIN_{key}")
            self.draw_arrow(135, y + 19, 160, y + 19)
            self.draw_arrow(260, y + 19, 285, y + 19)
            self.draw_arrow(385, y + 19, 475, 130)
        self.draw_box(490, 112, "DRONE\nASSEMBLY", "ASSEMBLY")
        self.draw_box(625, 112, "FINAL\nQC", "FINAL_QC")
        self.draw_box(760, 112, "PACK", "PACK")
        self.draw_box(895, 112, "SHIP", "SHIP")
        self.draw_arrow(590, 131, 625, 131)
        self.draw_arrow(725, 131, 760, 131)
        self.draw_arrow(860, 131, 895, 131)

        snap = self.line.snapshot()
        for idx, name in enumerate(COMPONENT_NAMES):
            y = rows[idx][1] + 19
            count = snap["bins"].get(name, 0)
            self.canvas.create_text(425, y, text=str(count), fill=ACCENT, font=("Consolas", 9, "bold"))

    def start_line(self):
        self.line.start()

    def stop_line(self):
        self.line.stop()

    def reset_line(self):
        self.line.reset()
        for row_id in self.tree.get_children():
            self.tree.delete(row_id)
        self.active_pipeline_step = -1
        self.draw_pipeline()

    def toggle_cooling(self):
        self.cooling_on = not self.cooling_on
        self.cooling_btn.config(text="●  COOLING ON" if self.cooling_on else "○  COOLING OFF",
                                bg=GREEN if self.cooling_on else "#64748b")

    def reset_alarm(self):
        self.line.last_error = ""
        self.alarm_label.config(text="■ SYSTEM: RESET", fg=TEXT)

    def loop(self):
        snap = self.line.tick()
        if snap.get("running"):
            self.active_pipeline_step = (self.active_pipeline_step + 1) % len(self.pipeline_steps)
        else:
            self.active_pipeline_step = -1
        total_rejects = len(snap.get("reject_events", []))

        for row_id in self.tree.get_children():
            self.tree.delete(row_id)
        for event in reversed(snap.get("reject_events", [])[-12:]):
            self.tree.insert("", "end", values=(event["item"], event["station"], event["reason"]))

        self.assembled_label.config(text=str(snap["parts_produced"]))
        self.reject_label.config(text=str(total_rejects))
        state = snap["state"]
        color = GREEN if state == "Productive" else ORANGE if state == "Standby" else RED
        self.state_lamp.config(text=f"■ {state}", fg=color)
        self.temp_box.config(text=f"{snap['battery_temperature']:.1f} C")
        cooling = 70 if self.cooling_on and state != "Unscheduled Downtime" else 0
        self.cooling_box.config(text=f"{cooling}%")
        self.controller_box.config(text="PID ON" if self.cooling_on else "IDLE")
        if state == "Unscheduled Downtime" or snap.get("last_error") or snap["battery_temperature"] > 45:
            self.alarm_label.config(text="■ MACHINE / BATTERY: ALARM", fg=RED)
        else:
            self.alarm_label.config(text="■ SYSTEM: IDLE", fg=TEXT)
        self.draw_pipeline()
        self.after(1100, self.loop)


if __name__ == "__main__":
    DroneHMI().mainloop()
