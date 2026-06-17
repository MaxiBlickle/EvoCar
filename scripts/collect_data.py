"""
Example: Data collection and calibration
Collects sensor data from simulation and saves it for calibration
"""

import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from simulation.src.environment import SimulationEnvironment
from simulation.src.calibration import CalibrationManager
from simulation.src.robot import RobotConfig
import numpy as np
import pandas as pd
from pathlib import Path


def collect_motor_response_data(env, duration=10.0):
    """
    Collect motor response data by running different speed commands
    """
    data = {
        'time': [],
        'cmd_speed_left': [],
        'cmd_speed_right': [],
        'motor_speed_left': [],
        'motor_speed_right': [],
        'encoder_left': [],
        'encoder_right': [],
        'position_x': [],
        'position_y': [],
    }
    
    timesteps = int(duration / env.time_step)
    
    for step in range(timesteps):
        sim_time = step * env.time_step
        
        # Vary motor speeds during experiment
        if sim_time < 2:
            left_speed = 30
            right_speed = 30
        elif sim_time < 4:
            left_speed = 60
            right_speed = 60
        elif sim_time < 6:
            left_speed = 60
            right_speed = 30
        elif sim_time < 8:
            left_speed = 30
            right_speed = 60
        else:
            left_speed = 0
            right_speed = 0
        
        obs = env.step(left_speed, right_speed)
        
        data['time'].append(sim_time)
        data['cmd_speed_left'].append(left_speed)
        data['cmd_speed_right'].append(right_speed)
        data['motor_speed_left'].append(obs['motor_speed_left'])
        data['motor_speed_right'].append(obs['motor_speed_right'])
        data['encoder_left'].append(obs['encoder_left'])
        data['encoder_right'].append(obs['encoder_right'])
        data['position_x'].append(obs['position'][0])
        data['position_y'].append(obs['position'][1])
    
    return pd.DataFrame(data)


def main():
    print("EvoCar - Data Collection and Calibration Example")
    print("=" * 60)
    
    # Setup paths
    data_dir = Path('../data/sensor_data')
    calibration_dir = Path('../data/calibration')
    data_dir.mkdir(parents=True, exist_ok=True)
    calibration_dir.mkdir(parents=True, exist_ok=True)
    
    # Create environment
    config = RobotConfig()
    env = SimulationEnvironment(robot_config=config, use_gui=False)
    
    print("Collecting motor response data...")
    df = collect_motor_response_data(env, duration=10.0)
    
    # Save data
    csv_path = data_dir / 'motor_response_data.csv'
    df.to_csv(csv_path, index=False)
    print(f"✓ Saved motor response data to {csv_path}")
    
    # Print statistics
    print("\nData Statistics:")
    print(f"  Samples: {len(df)}")
    print(f"  Duration: {df['time'].iloc[-1]:.2f}s")
    print(f"\nMotor Speed Statistics:")
    print(f"  Left motor - Command: {df['cmd_speed_left'].mean():.1f} ± {df['cmd_speed_left'].std():.1f} rad/s")
    print(f"  Left motor - Actual: {df['motor_speed_left'].mean():.1f} ± {df['motor_speed_left'].std():.1f} rad/s")
    print(f"  Right motor - Command: {df['cmd_speed_right'].mean():.1f} ± {df['cmd_speed_right'].std():.1f} rad/s")
    print(f"  Right motor - Actual: {df['motor_speed_right'].mean():.1f} ± {df['motor_speed_right'].std():.1f} rad/s")
    
    print("\nTrajectory Statistics:")
    print(f"  Final position: ({df['position_x'].iloc[-1]:.3f}, {df['position_y'].iloc[-1]:.3f})")
    print(f"  Total distance: {np.sqrt(df['position_x'].iloc[-1]**2 + df['position_y'].iloc[-1]**2):.3f} m")
    
    # Initialize calibration (placeholder for now)
    calib_mgr = CalibrationManager()
    calib_path = calibration_dir / 'calibration_params.json'
    calib_mgr.save(str(calib_path))
    print(f"\n✓ Saved calibration file to {calib_path}")
    
    env.close()
    print("\n" + "=" * 60)
    print("Data collection complete!")


if __name__ == "__main__":
    main()
