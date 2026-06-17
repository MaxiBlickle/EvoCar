"""
Parameter optimization module
Optimizes robot driving parameters in simulation
"""

import numpy as np
from typing import Callable, Dict, Tuple, List
from scipy.optimize import minimize, differential_evolution


class ParameterOptimizer:
    """Optimizes robot parameters for specific objectives"""
    
    def __init__(self, objective_fn: Callable, num_params: int):
        """
        Initialize optimizer
        
        Args:
            objective_fn: Function to minimize/maximize
            num_params: Number of parameters to optimize
        """
        self.objective_fn = objective_fn
        self.num_params = num_params
        self.optimization_history = []
    
    def optimize_nelder_mead(self,
                            initial_params: np.ndarray,
                            bounds: List[Tuple[float, float]] = None,
                            max_iterations: int = 100) -> Dict:
        """
        Optimize using Nelder-Mead method
        
        Args:
            initial_params: Initial parameter values
            bounds: Optional parameter bounds
            max_iterations: Maximum iterations
            
        Returns:
            Optimization result dictionary
        """
        result = minimize(
            self.objective_fn,
            initial_params,
            method='Nelder-Mead',
            options={'maxiter': max_iterations}
        )
        
        return {
            'params': result.x,
            'loss': result.fun,
            'success': result.success,
            'method': 'Nelder-Mead',
            'iterations': result.nit
        }
    
    def optimize_differential_evolution(self,
                                       bounds: List[Tuple[float, float]],
                                       max_iterations: int = 100,
                                       population_size: int = 20) -> Dict:
        """
        Optimize using differential evolution (global optimization)
        
        Args:
            bounds: Parameter bounds [(min, max), ...]
            max_iterations: Maximum iterations
            population_size: Population size for algorithm
            
        Returns:
            Optimization result dictionary
        """
        result = differential_evolution(
            self.objective_fn,
            bounds,
            maxiter=max_iterations,
            popsize=population_size,
            seed=42
        )
        
        return {
            'params': result.x,
            'loss': result.fun,
            'success': result.success,
            'method': 'Differential Evolution',
            'iterations': result.nfev
        }
    
    def optimize_grid_search(self,
                            param_ranges: List[np.ndarray],
                            verbose: bool = True) -> Dict:
        """
        Optimize using grid search
        
        Args:
            param_ranges: List of parameter value arrays for each dimension
            verbose: Print progress
            
        Returns:
            Optimization result dictionary
        """
        best_loss = float('inf')
        best_params = None
        total_combinations = np.prod([len(r) for r in param_ranges])
        
        def grid_iterator(ranges):
            """Generate all combinations from ranges"""
            if not ranges:
                yield []
            else:
                for val in ranges[0]:
                    for combo in grid_iterator(ranges[1:]):
                        yield [val] + combo
        
        for i, params in enumerate(grid_iterator(param_ranges)):
            loss = self.objective_fn(np.array(params))
            
            if loss < best_loss:
                best_loss = loss
                best_params = np.array(params)
            
            if verbose and (i + 1) % max(1, total_combinations // 10) == 0:
                print(f"Grid search: {i + 1}/{int(total_combinations)} completed")
        
        return {
            'params': best_params,
            'loss': best_loss,
            'success': True,
            'method': 'Grid Search',
            'iterations': total_combinations
        }
    
    def record_iteration(self, params: np.ndarray, loss: float):
        """Record an optimization iteration"""
        self.optimization_history.append({
            'params': params.copy(),
            'loss': loss
        })
    
    def get_history(self) -> List[Dict]:
        """Get optimization history"""
        return self.optimization_history.copy()
