# Small-Satellite Solar-Capacitor Energy System Simulation

`sim_esys_cap.py` is a command-line Python script that simulates a small-satellite energy system harvesting solar power into a capacitor buffer with effective series resistance (`ESR`), hysteresis voltage thresholds (`vhi` and `vlo`), and CSV telemetry logging.

## Usage

```bash
python3 sim_esys_cap.py sa_m2 eff vmp c_f esr_ohm q0_c p_on_w vhi vlo dt_s dur_s log_dir

```
## Parameters
sa_m2: Active solar cell surface area (m^2)

eff: Solar cell conversion efficiency (0.0 to 1.0)

vmp: Solar array maximum power point voltage (V)

c_f: Energy buffer capacitance (F)

esr_ohm: Capacitor effective series resistance (ohm)

q0_c: Initial charge stored in the capacitor (C)

p_on_w: Load power draw during active operation (W)

vhi: Node voltage threshold to turn load power on (V)

vlo: Node voltage threshold to turn load power off (V)

dt_s: Simulation time step (s)

dur_s: Total simulation duration (s)

log_dir: Output directory for generated CSV log files (created automatically if it does not exist)

Outputs
The script writes three CSV files into log_dir:

log-node-v.csv: Timestamps (t_s) and calculated node voltage (Node Voltage (V))

log-buff-v.csv: Timestamps (t_s) and capacitor buffer voltage (Buffer Voltage (V))

log-states.csv: Timestamps (t_s) when operating states or limit conditions occur (OFF, VHI, VLO, power too high, or node voltage too high)

## Author
Written by Pranav Griddaluri.
