# EvoCar — Sim-to-Real Digital Twin Platform

A 2-wheel differential drive robot built around a **sim-to-real feedback loop**: drive the real hardware, capture sensor data, calibrate the simulation until sim ≈ real, then run thousands of virtual trials to optimize motor parameters — and transfer the best ones back to hardware.

The goal isn't "robot drives straight." The goal is a validated digital twin that makes virtual experiments meaningful.

---

## The Loop

```
Real hardware drive
       │
       ▼
Sensor data (IMU, encoder, current) via ESP32 → CSV
       │
       ▼
Calibrate PyBullet simulation  ←──── iterate
       │  (minimize Δ between sim trajectory and real trajectory)
       ▼
10,000 virtual parameter sweeps  (Differential Evolution)
       │
       ▼
Transfer best motor parameters → back to hardware
```

---

## Hardware

| Component          | Role                                             | Status  |
|--------------------|--------------------------------------------------|---------|
| ESP32              | Microcontroller, data logging over Serial        | Ordered |
| TB6612FNG          | Dual DC motor driver (PWM)                       | Ordered |
| MPU6050            | IMU — 3-axis gyroscope + accelerometer          | Ordered |
| Quadrature encoder | Wheel speed, odometry                            | Ordered |
| INA219             | Current + voltage measurement per motor          | Ordered |
| 2× DC motors       | Differential drive                               | Ordered |

Enclosure designed in SolidWorks, printed via FDM.

---

## Software Stack

| Layer        | Technology                                                        |
|--------------|-------------------------------------------------------------------|
| Simulation   | Python · PyBullet · NumPy                                        |
| Optimization | SciPy `differential_evolution` (global, population-based)        |
| Firmware     | PlatformIO · Arduino framework on ESP32                          |
| Data logging | Serial → Python → CSV                                            |
| Analysis     | pandas · matplotlib · scipy                                      |

---

## Repository Structure

```
EvoCar/
├── simulation/
│   └── src/
│       ├── environment.py   # PyBullet physics environment
│       ├── robot.py         # DifferentialDriveRobot model + sensor simulation
│       ├── optimizer.py     # Differential Evolution + Nelder-Mead + Grid Search
│       └── calibration.py   # Sim-vs-real comparison
├── firmware/
│   └── esp32/               # PlatformIO project (Phase 2)
├── scripts/
│   ├── test_simulation.py   # Run and visualize a simulated drive
│   └── collect_data.py      # Serial logger for real hardware data
├── hardware/
│   └── specs.md             # Hardware parameters (filled in Phase 2 with real measurements)
├── data/                    # Raw CSV drive logs
├── docs/                    # Hardware setup, calibration guide, simulation guide
├── PHASES.md                # Detailed milestone plan
└── JOURNAL.md               # Development log
```

---

## Current Status

### ✅ Phase 1 — Simulation (complete)
- PyBullet environment with physics engine (gravity, timestep, ground plane)
- `DifferentialDriveRobot` class with differential drive kinematics
- Simulated sensor stack: encoder ticks, IMU (gyro + accel + noise), motor current
- `ParameterOptimizer` with three strategies: Differential Evolution (global), Nelder-Mead, Grid Search
- Test script runs without errors: `python scripts/test_simulation.py`

### 🔧 Phase 2 — Firmware (next, hardware arriving)
- PlatformIO firmware: TB6612FNG motor control, encoder interrupts, MPU6050 + INA219 via I2C
- Serial CSV output: `timestamp, left_rpm, right_rpm, ax, ay, gz, current, voltage`

### 📋 Phase 3 — Calibration
- Compare real drive trajectories vs. simulation
- Tune physics parameters (friction, inertia, motor curve) to minimize sim-real gap

### 📋 Phase 4 — Optimization
- 10,000 virtual drives via Differential Evolution on PWM gain parameters
- Transfer optimized parameters to hardware and validate

---

## Quick Start

```bash
# Clone and set up
git clone https://github.com/MaxiBlickle/EvoCar.git
cd EvoCar
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r simulation/requirements.txt

# Run simulation
python scripts/test_simulation.py
```

> Requires PyBullet. GUI mode opens the physics visualizer by default.

---

## Why Differential Evolution?

The motor parameter space (PWM gains, acceleration ramp) is non-convex and poorly behaved — gradients are unreliable because the sim-to-real gap introduces noise in every evaluation. Differential Evolution handles this well: it's a population-based global optimizer that doesn't require gradient information and naturally avoids local minima. Once the simulation is calibrated, running 10k virtual evaluations costs seconds. Running them on real hardware would take hours and wear out the motors.

---

## Author

Maximilian Blickle · [GitHub](https://github.com/MaxiBlickle) · Electrical Engineering, Hochschule München
