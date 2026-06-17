# Calibration Guide for EvoCar

Systematic process for aligning simulation with real robot sensor measurements.

## 🎯 Calibration Objectives

1. **Motor Speed Calibration**: Match simulated motor speeds to real motor speeds
2. **Encoder Calibration**: Align encoder tick counts across sim and hardware
3. **IMU Calibration**: Remove bias, scale, and noise from accelerometer and gyroscope
4. **Trajectory Calibration**: Ensure simulated paths match real-world trajectories

## 📊 Calibration Workflow

```
Step 1: Data Collection
├─ Collect sim data (motor commands → sensor responses)
└─ Collect real robot data (same commands)

Step 2: Analysis
├─ Extract motor response curves
├─ Compute encoder drift
├─ Analyze IMU noise characteristics
└─ Compare trajectories

Step 3: Parameter Estimation
├─ Fit scale factors
├─ Estimate biases
└─ Model noise

Step 4: Validation
├─ Test on new trajectories
├─ Verify predictions
└─ Iterate if needed
```

## 🔄 Motor Speed Calibration

### Theory

The relationship between motor command (PWM) and actual speed is often nonlinear:

$$\omega_{actual} = scale \cdot \omega_{command} + offset$$

Where:
- $\omega_{command}$: Commanded motor speed (0-255 PWM or 0-100 rad/s)
- $\omega_{actual}$: Measured motor speed from encoder
- $scale$: Linear scaling factor
- $offset$: Constant offset (usually from friction)

### Procedure

```python
import numpy as np
from scipy.optimize import curve_fit
import pandas as pd

# 1. Collect motor response data from both sim and real robot
sim_data = pd.read_csv('data/sensor_data/motor_response_sim.csv')
robot_data = pd.read_csv('data/sensor_data/motor_response_robot.csv')

# 2. Define linear response model
def motor_model(cmd, scale, offset):
    return scale * cmd + offset

# 3. Fit model using least squares
params_left, _ = curve_fit(
    motor_model,
    robot_data['cmd_speed_left'],
    robot_data['motor_speed_left'],
    p0=[1.0, 0.0],  # Initial guess
)

params_right, _ = curve_fit(
    motor_model,
    robot_data['cmd_speed_right'],
    robot_data['motor_speed_right'],
    p0=[1.0, 0.0],
)

print(f"Left motor: scale={params_left[0]:.4f}, offset={params_left[1]:.4f}")
print(f"Right motor: scale={params_right[0]:.4f}, offset={params_right[1]:.4f}")

# 4. Save calibration
calib_params = {
    'motor_speed_scale_left': float(params_left[0]),
    'motor_speed_offset_left': float(params_left[1]),
    'motor_speed_scale_right': float(params_right[0]),
    'motor_speed_offset_right': float(params_right[1]),
}

import json
with open('data/calibration/motor_calibration.json', 'w') as f:
    json.dump(calib_params, f, indent=2)
```

### Visualization

```python
import matplotlib.pyplot as plt

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

# Left motor
ax1.scatter(robot_data['cmd_speed_left'], robot_data['motor_speed_left'], 
           alpha=0.5, label='Real Robot', s=10)
cmd_range = np.linspace(robot_data['cmd_speed_left'].min(), 
                        robot_data['cmd_speed_left'].max(), 100)
ax1.plot(cmd_range, motor_model(cmd_range, *params_left), 
        'r-', label='Fitted Model', linewidth=2)
ax1.set_xlabel('Command Speed (rad/s)')
ax1.set_ylabel('Actual Speed (rad/s)')
ax1.set_title('Left Motor Response')
ax1.grid(True, alpha=0.3)
ax1.legend()

# Right motor
ax2.scatter(robot_data['cmd_speed_right'], robot_data['motor_speed_right'],
           alpha=0.5, label='Real Robot', s=10)
ax2.plot(cmd_range, motor_model(cmd_range, *params_right),
        'r-', label='Fitted Model', linewidth=2)
ax2.set_xlabel('Command Speed (rad/s)')
ax2.set_ylabel('Actual Speed (rad/s)')
ax2.set_title('Right Motor Response')
ax2.grid(True, alpha=0.3)
ax2.legend()

plt.tight_layout()
plt.savefig('data/results/motor_calibration.png', dpi=150)
plt.show()
```

## 🎲 Encoder Calibration

### Theory

Encoder ticks should map linearly to distance:

$$distance = \frac{ticks}{ticks\_per\_revolution} \times \pi \times wheel\_diameter$$

Calibration involves:
1. Moving known distances
2. Counting encoder ticks
3. Refining wheel diameter estimate

### Procedure

```python
# 1. Move robot in straight line for known distance
# Command: MOTOR 100 100 (straight motion)
# Measure actual distance traveled: d_real = 1.0 m (example)
# Record encoder ticks: left_ticks = 150, right_ticks = 148

real_distance = 1.0  # meters
encoder_left = 150
encoder_right = 148
encoder_avg = (encoder_left + encoder_right) / 2

# Known configuration
wheel_sep = 0.1      # 10 cm between wheels
config_wheel_radius = 0.03  # Initial estimate

# Compute effective wheel radius
effective_wheel_radius = real_distance / (2 * np.pi * encoder_avg)
print(f"Effective wheel radius: {effective_wheel_radius:.6f} m")

# Correction factor
correction_factor = effective_wheel_radius / config_wheel_radius
print(f"Encoder scale factor: {correction_factor:.4f}")

# 2. Repeat for multiple distances to verify
distances = [0.5, 1.0, 1.5, 2.0]  # Multiple test distances
correction_factors = []

for d in distances:
    # Collect encoder data for this distance
    # ... (collect from robot) ...
    # Calculate correction factor
    pass

# Average correction factors
avg_correction = np.mean(correction_factors)
print(f"Average encoder scale: {avg_correction:.4f}")
```

## 📡 IMU Calibration

### Accelerometer Calibration

**Step 1: Collect 6-Point Calibration Data**

Place robot in 6 orientations (±X, ±Y, ±Z up):
```
Up (+Z):    accel ≈ [0, 0, 9.81]
Down (-Z):  accel ≈ [0, 0, -9.81]
Right (+X): accel ≈ [9.81, 0, 0]
Left (-X):  accel ≈ [-9.81, 0, 0]
Forward (+Y): accel ≈ [0, 9.81, 0]
Back (-Y):  accel ≈ [0, -9.81, 0]
```

**Step 2: Compute Bias and Scale**

```python
import numpy as np

# Measurements in each orientation (raw ADC counts)
# These should be read directly from MPU6050
measurements = {
    '+Z': np.array([100, 95, 800]),
    '-Z': np.array([95, 100, -810]),
    '+X': np.array([800, 100, 95]),
    '-X': np.array([-810, 100, 100]),
    '+Y': np.array([100, 800, 95]),
    '-Y': np.array([100, -810, 100]),
}

# For each axis, calculate bias and scale
def calibrate_axis(plus_val, minus_val, g_std=9.81):
    """Calibrate one axis"""
    # Bias (midpoint)
    bias = (plus_val + minus_val) / 2
    
    # Scale (difference)
    diff = abs(plus_val - minus_val)
    scale = (2 * g_std) / diff
    
    return bias, scale

# X-axis
ax_bias, ax_scale = calibrate_axis(
    measurements['+X'][0], 
    measurements['-X'][0]
)

# Y-axis
ay_bias, ay_scale = calibrate_axis(
    measurements['+Y'][1],
    measurements['-Y'][1]
)

# Z-axis
az_bias, az_scale = calibrate_axis(
    measurements['+Z'][2],
    measurements['-Z'][2]
)

print(f"Accel X: bias={ax_bias:.1f}, scale={ax_scale:.4f}")
print(f"Accel Y: bias={ay_bias:.1f}, scale={ay_scale:.4f}")
print(f"Accel Z: bias={az_bias:.1f}, scale={az_scale:.4f}")

# Corrected acceleration
accel_raw = np.array([100, 95, 800])  # Example raw reading
accel_corrected = np.array([
    (accel_raw[0] - ax_bias) * ax_scale,
    (accel_raw[1] - ay_bias) * ay_scale,
    (accel_raw[2] - az_bias) * az_scale,
])
```

### Gyroscope Calibration

**Static Bias Estimation:**

```python
# 1. Place robot on flat surface
# 2. Keep completely still for 30 seconds
# 3. Record gyroscope readings

gyro_readings = []
for i in range(300):  # 30 seconds at 10 Hz
    gyro = read_gyro()  # Your serial read function
    gyro_readings.append(gyro)

gyro_readings = np.array(gyro_readings)

# Compute bias (mean of static readings)
gyro_bias = gyro_readings.mean(axis=0)
print(f"Gyro bias: {gyro_bias}")

# Compute noise (std of static readings)
gyro_noise_std = gyro_readings.std(axis=0)
print(f"Gyro noise std: {gyro_noise_std}")
```

## 📈 Trajectory Validation

### Compare Sim vs Real Trajectories

```python
import pandas as pd
import matplotlib.pyplot as plt

# Load data
sim_data = pd.read_csv('data/sensor_data/sim_trajectory.csv')
real_data = pd.read_csv('data/sensor_data/real_trajectory.csv')

# Plot trajectories
fig, ax = plt.subplots(figsize=(10, 8))

ax.plot(sim_data['position_x'], sim_data['position_y'], 
       label='Simulation', linewidth=2)
ax.plot(real_data['position_x'], real_data['position_y'], 
       label='Real Robot', linewidth=2, linestyle='--')

ax.scatter([0], [0], color='green', s=100, marker='o', label='Start', zorder=5)
ax.scatter([sim_data['position_x'].iloc[-1]], [sim_data['position_y'].iloc[-1]],
          color='red', s=100, marker='s', label='Sim End', zorder=5)
ax.scatter([real_data['position_x'].iloc[-1]], [real_data['position_y'].iloc[-1]],
          color='red', s=100, marker='^', label='Real End', zorder=5)

ax.set_xlabel('X (m)')
ax.set_ylabel('Y (m)')
ax.set_title('Trajectory Comparison: Simulation vs Real Robot')
ax.grid(True, alpha=0.3)
ax.axis('equal')
ax.legend()

plt.tight_layout()
plt.savefig('data/results/trajectory_comparison.png', dpi=150)
plt.show()

# Calculate error metrics
sim_error = np.sqrt(
    (sim_data['position_x'].iloc[-1] - real_data['position_x'].iloc[-1])**2 +
    (sim_data['position_y'].iloc[-1] - real_data['position_y'].iloc[-1])**2
)
print(f"Final position error: {sim_error*100:.2f} cm")
```

## 🔄 Iterative Refinement

```python
# Iterative calibration loop
for iteration in range(5):
    print(f"\n=== Calibration Iteration {iteration+1} ===")
    
    # 1. Run test trajectory in simulation
    # ... run simulation ...
    
    # 2. Run same trajectory on real robot
    # ... collect real data via ESP32 ...
    
    # 3. Compare results
    sim_error = compute_error(sim_data, real_data)
    print(f"Error: {sim_error}")
    
    # 4. Update calibration parameters
    if sim_error < 0.05:  # Threshold: 5 cm
        print("Calibration converged!")
        break
    
    # Update parameters based on error
    # (e.g., scale factors, biases)
    update_calibration_parameters(error=sim_error)
    
    # 5. Repeat
```

## ✅ Validation Checklist

- [ ] Motor response curves match between sim and robot (±5%)
- [ ] Encoder measurements match distances traveled (±3%)
- [ ] IMU readings have <2% bias after calibration
- [ ] Trajectories overlap within 10cm over 1-meter distances
- [ ] Same motor commands produce similar motion in both
- [ ] Calibration parameters saved to `data/calibration/`
- [ ] Parameters documented with collection date and conditions

## 📚 References

- [Gyroscope Bias Estimation Techniques](https://en.wikipedia.org/wiki/Inertial_measurement_unit)
- [Accelerometer Calibration Methods](https://www.mathworks.com/help/phys/ref/accelerometercalibration.html)
- [Differential Drive Kinematics](https://en.wikipedia.org/wiki/Differential_steering)
