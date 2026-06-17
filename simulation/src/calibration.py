"""
Calibration module for sim-to-real transfer
Handles alignment between simulation and real robot sensor data
"""

import numpy as np
from typing import Dict, Tuple, List
import json
from pathlib import Path


class CalibrationManager:
    """Manages calibration parameters between simulation and real robot"""
    
    def __init__(self, calibration_file: str = None):
        """
        Initialize calibration manager
        
        Args:
            calibration_file: Path to saved calibration parameters
        """
        self.calibration_params = {
            'motor_speed_scale': 1.0,
            'encoder_scale_left': 1.0,
            'encoder_scale_right': 1.0,
            'imu_accel_bias': np.array([0.0, 0.0, 0.0]),
            'imu_accel_scale': np.array([1.0, 1.0, 1.0]),
            'imu_gyro_bias': np.array([0.0, 0.0, 0.0]),
            'imu_gyro_scale': np.array([1.0, 1.0, 1.0]),
            'wheel_radius': 0.03,  # TODO: duplicates RobotConfig default — should be injected from RobotConfig, not hardcoded here
            'wheel_separation': 0.1,  # TODO: same — will silently diverge if RobotConfig changes
        }
        
        if calibration_file and Path(calibration_file).exists():
            self.load(calibration_file)
    
    def add_measurement_pair(self, sim_data: Dict, real_data: Dict):
        """
        Add a measurement pair for calibration

        Args:
            sim_data: Simulation sensor readings
            real_data: Real robot sensor readings
        """
        # TODO (Phase 3, M3.4): implement data storage — currently throws away all data silently.
        # Add self._measurement_pairs list in __init__ and append here.
        # Note: add_measurement_pair() and compute_calibration() have disconnected APIs —
        # compute_calibration() takes pairs as argument but add_measurement_pair() stores nothing.
        # Decide on one interface before implementing.
        pass

    def compute_calibration(self, measurement_pairs: List[Tuple[Dict, Dict]]) -> dict:
        """
        Compute calibration parameters from measurement pairs

        Args:
            measurement_pairs: List of (sim_data, real_data) tuples

        Returns:
            Calibration parameters dictionary
        """
        # TODO (Phase 3, M3.4): implement least-squares fitting for motor_speed_scale,
        # encoder_scale_left/right, wheel_radius, wheel_separation.
        # Currently returns identity/default params — no actual calibration happens.
        return self.calibration_params
    
    def apply_calibration(self, sim_data: Dict) -> Dict:
        """
        Apply calibration to simulation data
        
        Args:
            sim_data: Raw simulation sensor readings
            
        Returns:
            Calibrated data matching real robot scale
        """
        calibrated = sim_data.copy()
        
        # Scale motor commands
        calibrated['motor_speed_left'] *= self.calibration_params['motor_speed_scale']
        calibrated['motor_speed_right'] *= self.calibration_params['motor_speed_scale']
        
        # Scale encoder readings
        calibrated['encoder_left'] *= self.calibration_params['encoder_scale_left']
        calibrated['encoder_right'] *= self.calibration_params['encoder_scale_right']
        
        # Calibrate IMU accelerometer
        calib_accel = (np.array(calibrated.get('imu_accel', [0, 0, 0])) 
                      - self.calibration_params['imu_accel_bias']) * self.calibration_params['imu_accel_scale']
        calibrated['imu_accel'] = calib_accel.tolist()
        
        # Calibrate IMU gyroscope
        calib_gyro = (np.array(calibrated.get('imu_gyro', [0, 0, 0])) 
                     - self.calibration_params['imu_gyro_bias']) * self.calibration_params['imu_gyro_scale']
        calibrated['imu_gyro'] = calib_gyro.tolist()
        
        return calibrated
    
    def save(self, filepath: str):
        """Save calibration parameters to file"""
        params_to_save = self.calibration_params.copy()
        # Convert numpy arrays to lists for JSON serialization
        for key, val in params_to_save.items():
            if isinstance(val, np.ndarray):
                params_to_save[key] = val.tolist()
        
        with open(filepath, 'w') as f:
            json.dump(params_to_save, f, indent=2)
    
    def load(self, filepath: str):
        """Load calibration parameters from file"""
        with open(filepath, 'r') as f:
            params = json.load(f)
        
        # Convert lists back to numpy arrays where needed
        for key in ['imu_accel_bias', 'imu_accel_scale', 'imu_gyro_bias', 'imu_gyro_scale']:
            if key in params:
                params[key] = np.array(params[key])
        
        self.calibration_params = params
