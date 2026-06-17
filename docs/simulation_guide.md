# PyBullet Simulation Guide for EvoCar

Getting started with the Python simulation environment.

## 📦 Installation

### Prerequisites
- Python 3.8+
- pip package manager
- Git (optional, for cloning)

### Setup Virtual Environment

```bash
# Navigate to project directory
cd EvoCar

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Linux/Mac:
source venv/bin/activate
# On Windows:
venv\Scripts\activate
```

### Install Dependencies

```bash
# Install required packages
pip install -r simulation/requirements.txt

# Verify installation
python -c "import pybullet; print(f'PyBullet {pybullet.__version__}')"
```

## 🎮 Running Simulations

### 1. Basic Movement Test

```bash
cd scripts
python test_simulation.py
```

**What you should see:**
- PyBullet GUI window opens
- Cylinder (robot) appears on gray ground plane
- Robot moves forward for 2 seconds
- Robot reverses for 2 seconds
- Robot spins clockwise for 1 second
- Terminal prints position, velocity, encoder counts

**Output example:**
```
Time: 0.50s
  Position: (0.075, 0.000)
  Velocity: 0.090 m/s
  Encoders: L=50, R=50

Time: 1.00s
  Position: (0.150, 0.000)
  Velocity: 0.090 m/s
  Encoders: L=100, R=100
```

### 2. Data Collection & Analysis

```bash
python collect_data.py
```

This script:
1. Runs motor response experiments with varying speeds
2. Saves sensor data to `data/sensor_data/motor_response_data.csv`
3. Prints statistics on motor speeds and trajectory
4. Generates calibration parameter file

**Expected output:**
```
EvoCar - Data Collection and Calibration Example
============================================================
Collecting motor response data...
✓ Saved motor response data to ../data/sensor_data/motor_response_data.csv

Data Statistics:
  Samples: 10000
  Duration: 10.00s

Motor Speed Statistics:
  Left motor - Command: 37.5 ± 19.2 rad/s
  Left motor - Actual: 37.5 ± 19.2 rad/s
  Right motor - Command: 37.5 ± 19.2 rad/s
  Right motor - Actual: 37.5 ± 19.2 rad/s

✓ Saved calibration file to ../data/calibration/calibration_params.json
```

## 🔧 Core API Reference

### Robot Configuration

```python
from simulation.src.robot import RobotConfig

config = RobotConfig(
    mass=1.0,                    # Robot mass (kg)
    wheel_radius=0.03,           # Wheel radius (m)
    wheel_separation=0.1,        # Distance between wheels (m)
    max_motor_speed=100.0,       # Max motor speed (rad/s)
    motor_max_voltage=12.0,      # Motor voltage (V)
    imu_noise_std=0.01,          # IMU noise std dev (m/s²)
    encoder_ticks_per_rev=20,    # Encoder resolution (ticks/rev)
)
```

### Creating Simulation Environment

```python
from simulation.src.environment import SimulationEnvironment

# GUI mode (interactive visualization)
env = SimulationEnvironment(
    robot_config=config,
    gravity=-9.81,           # Gravity (m/s²)
    time_step=0.001,         # Physics timestep (s)
    use_gui=True,            # Use PyBullet GUI
)

# Headless mode (faster, for data collection)
env = SimulationEnvironment(
    robot_config=config,
    use_gui=False,           # Run without GUI
)
```

### Running Simulation Steps

```python
import numpy as np

# Reset environment
obs = env.reset()

# Run simulation for N steps
for step in range(1000):
    # Set motor speeds (rad/s)
    left_motor_speed = 50.0
    right_motor_speed = 50.0
    
    # Execute one timestep
    obs = env.step(left_motor_speed, right_motor_speed)
    
    # Access sensor data
    position = obs['position']           # [x, y, z]
    velocity = obs['velocity']           # [vx, vy, vz]
    encoder_left = obs['encoder_left']   # ticks
    encoder_right = obs['encoder_right'] # ticks
    imu_accel = obs['imu_accel']        # [ax, ay, az] m/s²
    imu_gyro = obs['imu_gyro']          # [gx, gy, gz] rad/s
    motor_speed_left = obs['motor_speed_left']   # rad/s
    motor_speed_right = obs['motor_speed_right'] # rad/s

# Clean up
env.close()
```

### Adding Obstacles

```python
# Add obstacles to environment
env.add_obstacles([
    {
        'type': 'box',
        'position': [0.5, 0.5, 0.05],
    },
    {
        'type': 'cylinder',
        'position': [-0.3, 0.2, 0.05],
        'radius': 0.05,
        'height': 0.1,
    },
])
```

### Calibration Management

```python
from simulation.src.calibration import CalibrationManager

# Load calibration
calib = CalibrationManager('data/calibration/calibration_params.json')

# Get raw and calibrated data
raw_data = obs
calibrated_data = calib.apply_calibration(raw_data)

# Modify calibration parameters
calib.calibration_params['motor_speed_scale'] = 0.95
calib.calibration_params['imu_accel_bias'] = [0.05, -0.02, 0.1]

# Save updated calibration
calib.save('data/calibration/calibration_params_updated.json')
```

### Parameter Optimization

```python
from simulation.src.optimizer import ParameterOptimizer
from scipy.optimize import minimize

# Define objective function
def objective_fn(params):
    """
    params: [motor_scale_left, motor_scale_right, wheel_radius]
    Returns: negative distance (maximize distance traveled)
    """
    env.reset()
    final_pos = None
    
    for step in range(500):
        obs = env.step(params[0] * 50, params[1] * 50)
        final_pos = obs['position']
    
    distance = np.sqrt(final_pos[0]**2 + final_pos[1]**2)
    return -distance  # Minimize negative distance

# Create optimizer
optimizer = ParameterOptimizer(objective_fn, num_params=3)

# Method 1: Nelder-Mead (local optimization)
result = optimizer.optimize_nelder_mead(
    initial_params=np.array([1.0, 1.0, 0.03]),
    max_iterations=100,
)

# Method 2: Differential Evolution (global optimization)
result = optimizer.optimize_differential_evolution(
    bounds=[(0.8, 1.2), (0.8, 1.2), (0.025, 0.035)],
    max_iterations=50,
    population_size=15,
)

print(f"Best params: {result['params']}")
print(f"Loss: {result['loss']}")
```

## 📊 Data Analysis Examples

### Analyzing Motor Response

```python
import pandas as pd
import matplotlib.pyplot as plt

# Load collected data
df = pd.read_csv('data/sensor_data/motor_response_data.csv')

# Plot motor speeds over time
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 6))

ax1.plot(df['time'], df['cmd_speed_left'], label='Command', linestyle='--')
ax1.plot(df['time'], df['motor_speed_left'], label='Actual')
ax1.set_ylabel('Left Motor Speed (rad/s)')
ax1.legend()

ax2.plot(df['time'], df['cmd_speed_right'], label='Command', linestyle='--')
ax2.plot(df['time'], df['motor_speed_right'], label='Actual')
ax2.set_ylabel('Right Motor Speed (rad/s)')
ax2.set_xlabel('Time (s)')
ax2.legend()

plt.tight_layout()
plt.savefig('data/results/motor_response.png')
plt.show()

# Calculate motor response lag
response_lag_left = (df['motor_speed_left'] == 0).idxmax()
print(f"Left motor response lag: {response_lag_left * 0.001:.3f}s")
```

### Trajectory Analysis

```python
# Extract and plot trajectory
df = pd.read_csv('data/sensor_data/motor_response_data.csv')

plt.figure(figsize=(8, 8))
plt.plot(df['position_x'], df['position_y'], linewidth=1)
plt.scatter(df['position_x'].iloc[0], df['position_y'].iloc[0], 
           color='green', s=100, label='Start')
plt.scatter(df['position_x'].iloc[-1], df['position_y'].iloc[-1], 
           color='red', s=100, label='End')
plt.xlabel('X (m)')
plt.ylabel('Y (m)')
plt.title('Robot Trajectory in Simulation')
plt.grid(True, alpha=0.3)
plt.axis('equal')
plt.legend()
plt.savefig('data/results/trajectory.png')
plt.show()
```

## 🎯 Advanced Topics

### Custom Objective Functions

```python
def target_tracking_objective(params):
    """
    Objective: Reach target position (1.0, 0.0) in minimum time
    params: [motor_scale_left, motor_scale_right]
    """
    target = np.array([1.0, 0.0, 0.0])
    env.reset()
    
    max_steps = 1000
    for step in range(max_steps):
        obs = env.step(params[0] * 50, params[1] * 50)
        pos = np.array(obs['position'])
        distance = np.linalg.norm(pos - target)
        
        if distance < 0.05:  # Target reached
            return -step  # Maximize speed (minimize steps)
    
    # Penalty for not reaching target
    final_distance = np.linalg.norm(np.array(obs['position']) - target)
    return 100.0 + final_distance
```

### Running Parallel Simulations

```python
from multiprocessing import Pool

def run_parallel_objective(params):
    """Each process gets its own environment"""
    env = SimulationEnvironment(use_gui=False)
    # ... run objective ...
    env.close()
    return loss

# Use multiple CPU cores
with Pool(processes=4) as pool:
    param_sets = [np.random.rand(3) for _ in range(100)]
    losses = pool.map(run_parallel_objective, param_sets)
```

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| PyBullet GUI doesn't appear | Make sure `use_gui=True` and you have a display |
| Slow simulation | Reduce `time_step` or use GUI=False, or reduce physics accuracy |
| Unrealistic physics | Check wheel radius and separation match your actual robot |
| Sensors give NaN | Check encoder/motor initialization |
| Import errors | Reinstall requirements: `pip install --upgrade -r requirements.txt` |

## 📚 Next Steps

1. ✅ Understand the simulation API
2. ⏭️ [Hardware Setup](hardware_setup.md) - Wire up the real robot
3. ⏭️ [Calibration Guide](calibration_guide.md) - Align sim with reality
