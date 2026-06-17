# EvoCar – Project Context

## What this is

EvoCar is my own sim-to-real digital twin project for a 2-wheel differential drive robot.
The goal: build the hardware, simulate it in PyBullet, then calibrate the simulation
against real sensor data until sim ≈ real.


## The Loop

```
Real drive → Sensor data → Calibrate simulation → 10,000 virtual runs → Better parameters → Back to hardware
```

## Hardware

| Component  | Function                          |
|------------|-----------------------------------|
| ESP32      | Microcontroller                   |
| TB6612FNG  | Motor driver (2x DC motor)        |
| MPU6050    | IMU — gyroscope + accelerometer   |
| Encoder    | Wheel speed, odometry             |
| INA219     | Current + voltage measurement     |
| 2x DC Motor| Left / right drive                |

## Software Stack

- **Simulation:** Python + PyBullet
- **Firmware:** PlatformIO + Arduino framework on ESP32
- **Data logging:** Serial → Python → CSV
- **Analysis:** pandas, matplotlib, scipy
- **Optimization:** Evolutionary algorithm on PWM parameters (Phase 4)

## Folder Structure

```
EvoCar/
├── simulation/     # PyBullet environment, robot model, physics parameters
├── hardware/       # Schematics, pin assignments, PlatformIO firmware project
├── data/           # Raw CSV data from real drives
├── analysis/       # Sim vs. real comparison, calibration, optimization
├── docs/           # Schematic images, photos, write-ups
├── CONTEXT.md      # This file
├── JOURNAL.md      # Progress log
├── MEDIA.md        # Content plan: shot-list, sim visualizations, showcase video structure
└── README.md       # Project overview
```

## Development Phases

### Phase 1 — Simulation (before hardware arrives)
- [ ] PyBullet environment: plane, gravity, camera
- [ ] Differential drive robot model
- [ ] `Robot` class: `set_velocity(left_pwm, right_pwm)`, `get_state()`
- [ ] Run a test path, plot trajectory

### Phase 2 — Firmware (when parts arrive)
- [ ] PlatformIO project under `hardware/firmware/`
- [ ] TB6612FNG motor control, PWM on both channels
- [ ] Encoder interrupt reader, RPM calculation
- [ ] MPU6050 via I2C
- [ ] INA219 via I2C
- [ ] Serial CSV output: `timestamp,left_rpm,right_rpm,ax,ay,gz,current,voltage`

### Phase 3 — Data & Calibration
- [ ] Python serial logger → timestamped CSV
- [ ] Record real drives
- [ ] Compare sim vs. real trajectory
- [ ] Tune physics parameters (friction, inertia, motor curve) until sim ≈ real

### Phase 4 — Evolutionary Optimization
- [ ] 10,000 virtual drives in simulation
- [ ] Optimize: `left_pwm_gain`, `right_pwm_gain`, `acceleration_ramp`
- [ ] Transfer best parameters to hardware and validate

## Session Start

At the start of each working session:
1. Read `PHASES.md` — operative phase plan with milestones and acceptance criteria
2. Read `JOURNAL.md` — progress log
3. Report current status: which milestones are done, which are open

## Sync Protocol

Whenever you make changes to the codebase — after writing or editing any file — do both of the following without being asked:

1. Update **SYNC.md** with a structured entry: what was built, which files changed, what's broken, what the next step is. This file is for AI assistants only, never committed to git.
2. Update **JOURNAL.md** with a short human-readable entry in first-person. What happened, what didn't work, what was learned. Personal tone, no polish, no summaries of summaries.

## Development Notes

- I2C addresses and ESP32 pin assignments are always verified against datasheets
- Progress, decisions and learnings are tracked in JOURNAL.md
