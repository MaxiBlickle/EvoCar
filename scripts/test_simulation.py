"""
Example: Simple simulation test
Runs the robot in simulation and tests basic movement
"""

import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from simulation.src.environment import SimulationEnvironment
from simulation.src.robot import RobotConfig
import numpy as np
import time


def main():
    print("EvoCar Simulation - Basic Movement Test")
    print("=" * 50)
    
    # Create robot config
    config = RobotConfig()
    
    # Create environment
    env = SimulationEnvironment(
        robot_config=config,
        use_gui=True,
        time_step=0.001
    )
    
    env.set_camera_position(distance=0.5, pitch=-45)
    
    print("Simulation environment created")
    print(f"Simulation time step: {env.time_step} s")
    
    # Run simulation for a few seconds
    simulation_time = 5.0  # seconds
    timesteps = int(simulation_time / env.time_step)
    
    print(f"\nRunning simulation for {simulation_time} seconds...")
    print("Moving forward, then backward, then spin...\n")
    
    step = 0
    try:
        while step < timesteps:
            # Phase 1: Move forward (0-2s)
            if step < int(2.0 / env.time_step):
                left_speed = 50.0
                right_speed = 50.0
            # Phase 2: Move backward (2-4s)
            elif step < int(4.0 / env.time_step):
                left_speed = -50.0
                right_speed = -50.0
            # Phase 3: Spin right (4-5s)
            else:
                left_speed = 50.0
                right_speed = -50.0
            
            # Execute one simulation step
            obs = env.step(left_speed, right_speed)
            
            # Print state every 0.5 seconds
            if step % int(0.5 / env.time_step) == 0:
                sim_time = step * env.time_step
                print(f"\nTime: {sim_time:.2f}s")
                print(f"  Position: ({obs['position'][0]:.3f}, {obs['position'][1]:.3f})")
                print(f"  Velocity: {np.linalg.norm(obs['velocity']):.3f} m/s")
                print(f"  Encoders: L={obs['encoder_left']:d}, R={obs['encoder_right']:d}")
                print(f"  IMU Accel: {obs['imu_accel']}")
            
            step += 1
        
        print("\n" + "=" * 50)
        print("Simulation completed successfully!")
        print(f"Final position: ({obs['position'][0]:.3f}, {obs['position'][1]:.3f})")
        
    except KeyboardInterrupt:
        print("\nSimulation interrupted by user")
    
    finally:
        env.close()
        print("Environment closed")


if __name__ == "__main__":
    main()
