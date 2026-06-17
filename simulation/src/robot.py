"""
Robot model for PyBullet simulation
Represents a 2-wheel differential drive robot
"""

import pybullet as p
import numpy as np
from dataclasses import dataclass
from typing import Tuple, List


@dataclass
class RobotConfig:
    """Configuration parameters for the robot"""
    mass: float = 1.0  # kg — TODO: weigh actual robot (Phase 2, M2.0) → see hardware/specs.md
    wheel_radius: float = 0.03  # meters — TODO: measure actual wheel (Phase 2, M2.0) → see hardware/specs.md
    wheel_separation: float = 0.1  # meters — TODO: measure actual axle width (Phase 2, M2.0) → see hardware/specs.md
    max_motor_speed: float = 100.0  # RPM — TODO: check motor datasheet (Phase 2, M2.0) → see hardware/specs.md
    motor_max_voltage: float = 12.0  # volts — TODO: check motor datasheet (Phase 2, M2.0) → see hardware/specs.md
    imu_noise_std: float = 0.01  # std dev — TODO: measure from MPU6050 datasheet (Phase 2, M2.0)
    encoder_ticks_per_rev: int = 20  # ticks — TODO: check encoder datasheet (Phase 2, M2.0) → see hardware/specs.md


class DifferentialDriveRobot:
    """PyBullet robot model for differential drive simulation"""
    
    def __init__(self, physics_client: int, config: RobotConfig, start_pos: List[float] = None):
        """
        Initialize robot in PyBullet
        
        Args:
            physics_client: PyBullet physics client ID
            config: Robot configuration
            start_pos: Initial position [x, y, z], defaults to [0, 0, 0.05]
        """
        self.physics_client = physics_client
        self.config = config
        self.start_pos = start_pos if start_pos else [0, 0, 0.05]
        
        # Robot state
        self.left_motor_speed = 0.0  # rad/s
        self.right_motor_speed = 0.0  # rad/s
        self.position = np.array(self.start_pos)
        self.orientation = np.array([0, 0, 0])  # yaw, pitch, roll
        self.velocity = np.array([0.0, 0.0, 0.0])
        self.angular_velocity = np.array([0.0, 0.0, 0.0])
        
        # Sensor data storage
        self.encoder_left_ticks = 0
        self.encoder_right_ticks = 0
        self.imu_accel = np.array([0.0, 0.0, 9.81])
        self.imu_gyro = np.array([0.0, 0.0, 0.0])
        self.current_left = 0.0
        self.current_right = 0.0
        
        self.body_id = None
        self._create_robot_body()
    
    def _create_robot_body(self):
        """Create robot body in PyBullet (simple cylinder for now)"""
        # Simple cylindrical body
        shape_id = p.createCollisionShape(
            p.GEOM_CYLINDER,
            radius=0.05,
            height=0.03,
            physicsClientId=self.physics_client
        )
        
        self.body_id = p.createMultiBody(
            baseMass=self.config.mass,
            baseCollisionShapeIndex=shape_id,
            basePosition=self.start_pos,
            physicsClientId=self.physics_client
        )
    
    def set_motor_speeds(self, left_speed: float, right_speed: float):
        """
        Set motor speeds in rad/s
        
        Args:
            left_speed: Left motor speed (rad/s)
            right_speed: Right motor speed (rad/s)
        """
        self.left_motor_speed = np.clip(left_speed, -self.config.max_motor_speed, self.config.max_motor_speed)
        self.right_motor_speed = np.clip(right_speed, -self.config.max_motor_speed, self.config.max_motor_speed)
        
        # Apply forces based on motor speeds
        self._update_physics()
    
    def _update_physics(self):
        """Update robot physics based on motor speeds"""
        # Convert motor speeds to linear and angular velocities
        # v = (omega_left + omega_right) * r / 2
        # omega = (omega_right - omega_left) * r / L
        
        r = self.config.wheel_radius
        L = self.config.wheel_separation
        
        linear_vel = (self.left_motor_speed + self.right_motor_speed) * r / 2.0
        angular_vel = (self.right_motor_speed - self.left_motor_speed) * r / L
        
        # Get current orientation
        _, quat = p.getBasePositionAndOrientation(self.body_id, self.physics_client)
        
        # Apply velocity (simplified - no force/torque calculation for now)
        # BUG: linear_vel is applied along world X axis regardless of robot heading.
        # quat is fetched above but never used. Robot can never travel in any direction
        # except ±X no matter how much it rotates. Fix in Phase 1 (M1.3):
        # rotate linear_vel by current yaw from quat before passing to resetBaseVelocity.
        p.resetBaseVelocity(
            self.body_id,
            linearVelocity=[linear_vel, 0, 0],  # TODO: rotate by yaw from quat
            angularVelocity=[0, 0, angular_vel],
            physicsClientId=self.physics_client
        )
    
    def update_sensors(self):
        """Update sensor readings from current state"""
        # Get position and orientation from PyBullet
        position_tuple, quat = p.getBasePositionAndOrientation(self.body_id, self.physics_client)
        self.position = np.array(position_tuple)
        velocity_tuple, angular_velocity_tuple = p.getBaseVelocity(self.body_id, self.physics_client)
        self.velocity = np.array(velocity_tuple)
        self.angular_velocity = np.array(angular_velocity_tuple)
        
        # Update encoder ticks
        # TODO: magic number 100 assumes max_motor_speed=100 RPM. If unit is rad/s this is wrong.
        # Units inconsistency: set_motor_speeds docstring says rad/s, max_motor_speed is RPM.
        # Fix in Phase 1 (M1.4): unify units and derive divisor from config.
        self.encoder_left_ticks += int(self.left_motor_speed * self.config.encoder_ticks_per_rev / 100)
        self.encoder_right_ticks += int(self.right_motor_speed * self.config.encoder_ticks_per_rev / 100)

        # Simulate IMU readings (with noise)
        # BUG: imu_accel is assigned velocity (m/s), not acceleration (m/s²).
        # A real IMU measures specific force, not velocity. Fix in Phase 1 (M1.4):
        # store previous velocity and compute acceleration as Δv/Δt, then add gravity vector.
        self.imu_accel = self.velocity + np.random.normal(0, self.config.imu_noise_std, 3)  # TODO: fix — should be acceleration not velocity
        self.imu_gyro = self.angular_velocity + np.random.normal(0, self.config.imu_noise_std, 3)

        # Simulate current draw (proportional to motor speed)
        # TODO: magic number 2.0 (max amps) — should be a config parameter
        self.current_left = abs(self.left_motor_speed) / self.config.max_motor_speed * 2.0  # 0-2A
        self.current_right = abs(self.right_motor_speed) / self.config.max_motor_speed * 2.0
    
    def get_state(self) -> dict:
        """Get current robot state"""
        return {
            'position': self.position.copy(),
            'velocity': self.velocity.copy(),
            'encoder_left': self.encoder_left_ticks,
            'encoder_right': self.encoder_right_ticks,
            'imu_accel': self.imu_accel.copy(),
            'imu_gyro': self.imu_gyro.copy(),
            'current_left': self.current_left,
            'current_right': self.current_right,
            'motor_speed_left': self.left_motor_speed,
            'motor_speed_right': self.right_motor_speed,
        }
    
    def reset(self):
        """Reset robot to initial state"""
        p.resetBasePositionAndOrientation(
            self.body_id,
            self.start_pos,
            [0, 0, 0, 1],
            self.physics_client
        )
        self.left_motor_speed = 0.0
        self.right_motor_speed = 0.0
        self.encoder_left_ticks = 0
        self.encoder_right_ticks = 0
