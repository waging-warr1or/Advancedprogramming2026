# AI Appendix

AI tools were used to support code generation, debugging, documentation drafting, and project structure planning.
The main AI assistance was used for:

1. Converting the sample production line idea into a drone production line.
2. Creating Python dataclasses and station classes for the backend.
3. Creating a Tkinter HMI similar to an industrial training panel.
4. Creating tests for the backend.
5. Drafting the explanation of tools, weaknesses, and future work.

Example prompts used:

- "Create a production line simulation in Python for a drone with frame, propellers, landing legs, battery, and flight controller. Use dataclasses, Enum, station classes, QC, assembly, and final inspection."
- "Create a Tkinter HMI for this drone line with start, stop, reset, counters, pipeline diagram, and rejection log."
- "Write pytest tests that prove the line can produce good drones and reject defective components."
- "Explain how GitHub, VS Code, Docker, InfluxDB, Grafana, and AI tools were used in the project."

Corrections made after AI generation:

- Replaced pencil-specific names with drone-specific components.
- Added drone defect reasons that match the product.
- Changed the HMI labels and pipeline to show five drone components.
- Checked that backend tests pass.
- Kept the implementation simple enough to explain in the final report.
