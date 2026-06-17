# Hardware Setup Guide for EvoCar

Complete wiring and assembly instructions for the 2-wheel differential drive robot.

## 📦 Bill of Materials (BOM)

| Component | Part # | Qty | Notes |
|-----------|--------|-----|-------|
| ESP32 Development Board | ESP32-DEVKIT-V1 | 1 | Dual-core, 240 MHz |
| Motor Driver | TB6612FNG | 1 | Dual H-bridge, supports up to 3A per motor |
| DC Motor (w/ encoder) | N20 or similar | 2 | Recommend 200 RPM, 6V rated |
| IMU Sensor | MPU-6050 | 1 | 6-DOF: 3x accel, 3x gyro |
| Current Sensor | INA219 | 1 | I2C, measures up to 26V, 3.2A |
| Battery Pack | 3S LiPo | 1 | 12V nominal, 2000+ mAh |
| USB Power Bank | Any | 1 | For ESP32 power during development |
| Motor Wheels | N20 compatible | 2 | ~6-8 cm diameter recommended |
| Robot Chassis | Custom or kit | 1 | 3D-printed or aluminum |
| Breadboard | 830-point | 1 | For prototyping connections |
| Jumper Wires | F-F, M-F | ~50 | Various colors helpful |
| Resistors | 10k, 4.7k Ohm | 10 | For I2C pull-ups |
| Capacitors | 100nF, 10µF | 10 | Decoupling and filtering |

## 🔌 Wiring Diagram

```
┌─────────────────────────────────────────────────────────┐
│                     ESP32 (DEVKIT-V1)                   │
│  GND  VIN  3V3  EN   D35  D34  D32  D27  D26  D25  TX0  │
│   │    │    │    │    │    │    │    │    │    │    │   │
│   │    │    │    │    │    │    │    │    │    │    │   │
│   ├────────────────────────────────────────────────────┼─ USB
│   │    │    │    │    │    │    │    │    │    │    │   │ (5V + GND)
│   │    │    │    │    │    │    │    │    │    │    │   │
└─────────────────────────────────────────────────────────┘
    │    │    │    │    │    │    │    │    │    │
    │    │    │    │    │    │    │    │    │    │
    │    │    ├────────────────────────────────────┐
    │    │    │                                   │
    │    │    ▼                                   ▼
    │    │   [VCC]─────┐                      [ENCODER]
    │    │             │                          │
    │    │             │  TB6612FNG               │
    │    │         ┌───┴───┬──────┬──────┐        │
    │    │         │GND VCC│ AO1  AO2│   │        │
    │    │         │       │ BO1  BO2│   │        │
    │    │         │ GND VCC│ IN1  IN2│   │        │
    │    │         │       │ IN3  IN4│   │        │
    │    │         │STBY   │        │   │        │
    │    │         └───┬───┴────┬───┴─┬─┘        │
    │    └─────────────┤        │ GND │          │
    │                 │        │     │          │
    │                 ▼        ▼     │          │
    │            [MOTOR_L]  [MOTOR_R]│          │
    │                                │          │
    └────────────────────────────────┴──────────┘
                   (Common GND)
```

## 🔧 Step-by-Step Wiring

### 1. Power Distribution

**Battery Connection (12V LiPo):**
- Battery `+` → TB6612FNG `VCC`
- Battery `GND` → Common GND node
- Battery `+` → INA219 `Vin` (optional, for current monitoring)
- Battery `GND` → INA219 `GND`

**ESP32 Power:**
- Common `GND` → ESP32 `GND` (use multiple pins)
- USB Power Bank `+5V` → ESP32 `VIN` (when testing, OR battery through LDO)

> **⚠️ WARNING**: Do NOT connect both USB and battery simultaneously at first. Use USB for programming/testing, battery for motor operation only.

### 2. Motor Driver (TB6612FNG)

| TB6612FNG Pin | ESP32 Pin | Function |
|---------------|-----------|----------|
| VCC | +12V | Motor supply |
| GND | GND | Ground |
| STBY | GPIO 33 | Standby (set HIGH to enable) |
| IN1 | GPIO 25 | Left motor direction bit 1 |
| IN2 | GPIO 26 | Left motor direction bit 2 |
| IN3 | GPIO 27 | Right motor direction bit 1 |
| IN4 | GPIO 32 | Right motor direction bit 2 |
| AO1, AO2 | Left Motor | Motor output (solder directly) |
| BO1, BO2 | Right Motor | Motor output (solder directly) |
| GND | GND | Ground return |

**Motor Connection Logic:**
```
For Left Motor:
  IN1=1, IN2=0 → Forward
  IN1=0, IN2=1 → Backward
  IN1=0, IN2=0 → Brake
  IN1=1, IN2=1 → Brake

Same logic for Right Motor (IN3, IN4)
```

### 3. Encoders

| Encoder Pin | ESP32 Pin | Function |
|-------------|-----------|----------|
| Signal (Left) | GPIO 34 | Interrupt input for left encoder |
| Signal (Right) | GPIO 35 | Interrupt input for right encoder |
| GND | GND | Ground |
| VCC | 3.3V | Power (if encoder has power pin) |

> **Note**: GPIO 34 & 35 are input-only pins (ADC). They cannot output PWM but work great for encoder interrupts.

### 4. IMU (MPU-6050)

| MPU-6050 Pin | ESP32 Pin | Function |
|--------------|-----------|----------|
| VCC | 3.3V | Power |
| GND | GND | Ground |
| SDA | GPIO 21 | I2C Data |
| SCL | GPIO 22 | I2C Clock |
| INT | GPIO 36 | Interrupt (optional) |
| AD0 | GND | Selects I2C address 0x68 |

**I2C Pull-up Resistors (if not on module):**
```
GPIO 21 (SDA) --[4.7k Ω]-- 3.3V
GPIO 22 (SCL) --[4.7k Ω]-- 3.3V
```

### 5. Current Sensor (INA219)

| INA219 Pin | Connection | Function |
|------------|------------|----------|
| VCC | 5V (from battery or LDO) | Power |
| GND | GND | Ground |
| SDA | GPIO 21 | I2C Data (shared with MPU) |
| SCL | GPIO 22 | I2C Clock (shared with MPU) |
| IN+ | Battery `+` side | Current input positive |
| IN- | TB6612FNG `VCC` | Current input negative |
| GND | GND | Ground return |

## 🔌 Connector Summary

### ESP32 Pin Usage

```
GPIO Mapping:
├── PWM Motor Outputs:
│   ├── GPIO 25 (LEFT_MOTOR_IN1)
│   ├── GPIO 26 (LEFT_MOTOR_IN2)
│   ├── GPIO 27 (RIGHT_MOTOR_IN1)
│   ├── GPIO 32 (RIGHT_MOTOR_IN2)
│   └── GPIO 33 (MOTOR_STBY - Enable)
│
├── Interrupt Inputs (Encoders):
│   ├── GPIO 34 (ENCODER_LEFT)
│   └── GPIO 35 (ENCODER_RIGHT)
│
├── I2C Bus (Sensors):
│   ├── GPIO 21 (SDA) - MPU6050, INA219
│   └── GPIO 22 (SCL) - MPU6050, INA219
│
├── Serial (Programming & Debug):
│   ├── TX0 (GPIO 1) - Debug output
│   └── RX0 (GPIO 3) - Serial input
│
└── Power:
    ├── GND (multiple pins)
    ├── VIN (12V from battery or 5V USB)
    └── 3.3V (LDO output for sensors)
```

## 🧪 Testing Connections

### 1. Multimeter Tests (Before Powering On)

```
1. Measure battery voltage: Should be 11.0-12.6V (3S LiPo)
2. Check for shorts:
   - Battery + to GND: Should show 10+ MΩ
   - TB6612FNG VCC to GND: Should show 10+ MΩ
3. Verify I2C pull-up resistors:
   - SDA to 3.3V: Should show ~4.7k Ω
   - SCL to 3.3V: Should show ~4.7k Ω
```

### 2. Serial Communication Test

```bash
# Connect USB, open serial monitor
pio device monitor --baud 115200

# You should see:
# EvoCar ESP32 Firmware Starting...
# Motors initialized
# MPU6050 initialized
# INA219 initialized
# Setup complete. Waiting for commands...
```

### 3. Motor Test

```bash
# In serial monitor, type:
MOTOR 100 100

# Robot should move forward
# LED on motor driver should light up
# Encoders should count up
```

### 4. Sensor Test

```bash
# Read sensor data:
READ

# Expected output:
# {"accel":[0.12,-0.05,9.81],"gyro":[0.01,0.02,-0.01],"current":0.0,"enc_l":125,"enc_r":126,"motor_l":12.34,"motor_r":12.40}
```

## 🐛 Troubleshooting

| Issue | Cause | Fix |
|-------|-------|-----|
| ESP32 won't upload | USB driver missing | Install CH340 driver or use USB-C cable |
| Motors don't move | STBY pin not HIGH | Check GPIO 33 in firmware |
| Motors move in opposite directions | Encoder wiring reversed | Swap AO1/AO2 or BO1/BO2 |
| IMU not detected | I2C address mismatch | Check AD0 pin connection |
| Erratic encoder readings | Noise on signal line | Add 100nF capacitor near encoder |
| Battery drains quickly | Shooting through (short circuit in TB6612FNG) | Reduce PWM frequency or increase timing |

## 📐 Mechanical Assembly

### Chassis Layout (Top View)
```
    ┌──────────────────┐
    │     ESP32        │  Mounted on top
    │                  │
    │   [IMU] [INA219] │  Sensors mounted forward
    │                  │
    ├──────────────────┤
    │ [TB6612FNG]      │  Motor driver in middle
    │                  │
    ├┬────────────────┬┤
    │ │              │ │  Wheels
    │ │              │ │
    │ │              │ │
    │ │              │ │
    └┴────────────────┴┘
 CW (Left)      (Right) CCW
```

### Motor Mounting
- Mount motors on sides (not back or front for stability)
- Ensure wheels align with center line
- Add caster wheel or sliding point at front/back for stability

## ✅ Checklist Before First Run

- [ ] All connections soldered and tested with multimeter
- [ ] Battery charged to 12.6V (but not plugged in yet)
- [ ] ESP32 firmware uploaded successfully
- [ ] Serial monitor shows "Setup complete"
- [ ] `MOTOR 0 0` command stops all motion
- [ ] `READ` command returns valid sensor data
- [ ] Motors respond to `MOTOR <left> <right>` commands
- [ ] Encoders count up when motors spin
- [ ] IMU readings change when board is tilted
- [ ] Current sensor reads ~0mA at idle, 100-500mA under load

## 🚀 Next: Running Python Simulation

Once hardware is verified, proceed to [simulation_guide.md](simulation_guide.md)
