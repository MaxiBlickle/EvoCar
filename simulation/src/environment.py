"""
PyBullet simulation environment for EvoCar
"""

import pybullet as p
import pybullet_data
import numpy as np
from typing import Tuple
import os

from simulation.src.robot import DifferentialDriveRobot, RobotConfig


class SimulationEnvironment:
    """PyBullet simulation environment for robot training and testing"""
    
    def __init__(self, 
                 robot_config: RobotConfig = None,
                 gravity: float = -9.81,
                 time_step: float = 0.001,
                 use_gui: bool = True):
        """
        Initialize simulation environment
        
        Args:
            robot_config: Robot configuration
            gravity: Gravity acceleration (m/s^2)
            time_step: Simulation time step (seconds)
            use_gui: Whether to use GUI mode
        """
        self.robot_config = robot_config or RobotConfig()
        self.time_step = time_step
        self.gravity = gravity
        self.use_gui = use_gui
        self.timestep_count = 0
        
        # Initialize PyBullet
        if use_gui:
            self.physics_client = p.connect(p.GUI)
        else:
            self.physics_client = p.connect(p.DIRECT)
        
        p.setAdditionalSearchPath(pybullet_data.getDataPath())
        p.setGravity(0, 0, gravity, physicsClientId=self.physics_client)
        p.setTimeStep(time_step, physicsClientId=self.physics_client)
        p.setPhysicsEngineParameter(
            numSubSteps=1,
            physicsClientId=self.physics_client
        )
        
        # Load ground plane
        p.loadURDF("plane.urdf", physicsClientId=self.physics_client)
        
        # Create robot
        self.robot = DifferentialDriveRobot(
            self.physics_client,
            self.robot_config
        )
        
        self.episode_timesteps = 0
    
    def step(self, left_motor_speed: float, right_motor_speed: float) -> dict:
        """
        Execute one simulation step
        
        Args:
            left_motor_speed: Left motor speed (rad/s)
            right_motor_speed: Right motor speed (rad/s)
            
        Returns:
            Dictionary with observation and sensor data
        """
        self.robot.set_motor_speeds(left_motor_speed, right_motor_speed)
        p.stepSimulation(self.physics_client)
        self.robot.update_sensors()
        
        self.timestep_count += 1
        self.episode_timesteps += 1
        
        observation = self.robot.get_state()
        return observation
    
    def reset(self) -> dict:
        """Reset environment to initial state"""
        self.robot.reset()
        self.episode_timesteps = 0
        return self.robot.get_state()
    
    def set_camera_position(self, distance: float = 0.3, yaw: float = 0, pitch: float = -45):
        """Set camera position for visualization"""
        if self.use_gui:
            p.resetDebugVisualizerCamera(
                cameraDistance=distance,
                cameraYaw=yaw,
                cameraPitch=pitch,
                cameraTargetPosition=[0, 0, 0],
                physicsClientId=self.physics_client
            )
    
    def add_obstacles(self, obstacles: list):
        """
        Add obstacles to environment
        
        Args:
            obstacles: List of obstacle definitions (dict with type, position, etc.)
        """
        for obs in obstacles:
            if obs['type'] == 'box':
                p.loadURDF(
                    "cube_small.urdf",
                    basePosition=obs['position'],
                    physicsClientId=self.physics_client
                )
            elif obs['type'] == 'cylinder':
                shape_id = p.createCollisionShape(
                    p.GEOM_CYLINDER,
                    radius=obs.get('radius', 0.05),
                    height=obs.get('height', 0.1),
                    physicsClientId=self.physics_client
                )
                p.createMultiBody(
                    baseMass=0,
                    baseCollisionShapeIndex=shape_id,
                    basePosition=obs['position'],
                    physicsClientId=self.physics_client
                )
    
    def close(self):
        """Close simulation environment"""
        p.disconnect(self.physics_client)
    
    def render(self):
        """Render current frame (only meaningful in GUI mode)"""
        if self.use_gui:
            pass  # PyBullet automatically renders in GUI mode
    
    def __del__(self):
        """Cleanup on deletion"""
        try:
            self.close()
        except:
            pass
