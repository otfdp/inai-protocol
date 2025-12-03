"""
INAI Solver
Implements entropy reduction algorithms

Works with production frame format:
{
    "id": "...",
    "variables": ["v0", "v1"],
    "constraints": [{"type": "and", "inputs": [...], "expected": true}],
    "initial_state": {...}
}
"""

from __future__ import annotations
import random
import time
from typing import Dict, List, Optional
from logic import Frame, Constraint, entropy

Bit = int


def random_initial(frame: Frame, bias: float = 0.5) -> Dict[str, Bit]:
    """
    Generate a random initial state.
    
    Args:
        frame: The logic frame
        bias: Probability of 1 (default 0.5 = uniform)
    
    Returns:
        Initial state dictionary
    """
    return {v: (1 if random.random() < bias else 0) for v in frame.variables}


def flip(state: Dict[str, Bit], var: str) -> Dict[str, Bit]:
    """Flip a variable's value."""
    new_state = state.copy()
    new_state[var] = 1 - new_state.get(var, 0)
    return new_state


def greedy_solve(
    frame: Frame,
    initial_state: Dict[str, Bit] = None,
    max_iters: int = 200,
    record: bool = True
) -> Dict:
    """
    Greedy solver - always takes best local improvement.
    
    Args:
        frame: The logic frame
        initial_state: Starting state (random if None)
        max_iters: Maximum iterations
        record: Whether to record trajectory
    
    Returns:
        Solution dictionary with trajectory
    """
    # Initialize state
    if initial_state is None:
        state = random_initial(frame)
    else:
        state = initial_state.copy()
    
    e0 = entropy(frame, state)
    e_current = e0
    
    trajectory = []
    if record:
        trajectory.append({
            'step': 0,
            'state': state.copy(),
            'entropy': e0,
            'action': 'initial'
        })
    
    t0 = time.perf_counter()
    
    for iteration in range(1, max_iters + 1):
        best_state = state
        best_entropy = e_current
        best_var = None
        
        # Try flipping each variable
        for var in frame.variables:
            trial_state = flip(state, var)
            trial_entropy = entropy(frame, trial_state)
            
            if trial_entropy < best_entropy:
                best_state = trial_state
                best_entropy = trial_entropy
                best_var = var
        
        # No improvement found
        if best_var is None:
            break
        
        # Accept improvement
        state = best_state
        e_current = best_entropy
        
        if record:
            trajectory.append({
                'step': iteration,
                'state': state.copy(),
                'entropy': e_current,
                'flipped': best_var,
                'action': 'flip'
            })
        
        # Perfect solution found
        if e_current == 0:
            break
    
    t1 = time.perf_counter()
    
    return {
        'initial_state': trajectory[0]['state'] if trajectory else state,
        'final_state': state,
        'initial_entropy': e0,
        'final_entropy': e_current,
        'deltaE': e0 - e_current,
        'steps': len(trajectory) - 1,
        'trajectory': trajectory,
        'compute_ms': (t1 - t0) * 1000.0,
        'converged': e_current == 0
    }


def random_walk_solve(
    frame: Frame,
    initial_state: Dict[str, Bit] = None,
    max_iters: int = 500,
    accept_prob: float = 0.1,
    record: bool = True
) -> Dict:
    """
    Random walk solver - sometimes accepts worse moves for exploration.
    
    Args:
        frame: The logic frame
        initial_state: Starting state (random if None)
        max_iters: Maximum iterations
        accept_prob: Probability of accepting a worse move
        record: Whether to record trajectory
    
    Returns:
        Solution dictionary with trajectory
    """
    if initial_state is None:
        state = random_initial(frame)
    else:
        state = initial_state.copy()
    
    e0 = entropy(frame, state)
    e_current = e0
    best_state = state.copy()
    best_entropy = e0
    
    trajectory = []
    if record:
        trajectory.append({
            'step': 0,
            'state': state.copy(),
            'entropy': e0,
            'action': 'initial'
        })
    
    t0 = time.perf_counter()
    
    for iteration in range(1, max_iters + 1):
        # Pick random variable to flip
        var = random.choice(frame.variables)
        trial_state = flip(state, var)
        trial_entropy = entropy(frame, trial_state)
        
        # Accept if better, or randomly accept worse
        accept = (trial_entropy < e_current) or (random.random() < accept_prob)
        
        if accept:
            state = trial_state
            e_current = trial_entropy
            
            if record:
                trajectory.append({
                    'step': iteration,
                    'state': state.copy(),
                    'entropy': e_current,
                    'flipped': var,
                    'action': 'flip'
                })
            
            # Track best seen
            if e_current < best_entropy:
                best_state = state.copy()
                best_entropy = e_current
        
        if e_current == 0:
            break
    
    t1 = time.perf_counter()
    
    # Return best seen state
    return {
        'initial_state': trajectory[0]['state'] if trajectory else state,
        'final_state': best_state,
        'initial_entropy': e0,
        'final_entropy': best_entropy,
        'deltaE': e0 - best_entropy,
        'steps': len(trajectory) - 1,
        'trajectory': trajectory,
        'compute_ms': (t1 - t0) * 1000.0,
        'converged': best_entropy == 0
    }


def solve(
    frame: Frame,
    method: str = 'greedy',
    initial_state: Dict[str, Bit] = None,
    max_iters: int = 200,
    record: bool = True
) -> Dict:
    """
    Solve a frame using specified method.
    
    Args:
        frame: The logic frame
        method: 'greedy' or 'random'
        initial_state: Starting state
        max_iters: Maximum iterations
        record: Record trajectory
    
    Returns:
        Solution dictionary
    """
    if method == 'greedy':
        return greedy_solve(frame, initial_state, max_iters, record)
    elif method == 'random':
        return random_walk_solve(frame, initial_state, max_iters, record=record)
    else:
        raise ValueError(f"Unknown method: {method}")


# CLI interface
if __name__ == "__main__":
    import json
    import argparse
    
    parser = argparse.ArgumentParser(description="INAI Frame Solver")
    parser.add_argument("frame", help="Path to frame JSON file")
    parser.add_argument("--method", choices=['greedy', 'random'], default='greedy')
    parser.add_argument("--max-iters", type=int, default=200)
    parser.add_argument("--seed", type=int, help="Random seed")
    
    args = parser.parse_args()
    
    if args.seed:
        random.seed(args.seed)
    
    # Load frame
    with open(args.frame) as f:
        frame_data = json.load(f)
    
    frame = Frame.from_dict(frame_data)
    
    print(f"Frame: {frame.id}")
    print(f"Variables: {len(frame.variables)}")
    print(f"Constraints: {len(frame.constraints)}")
    print()
    
    # Solve
    result = solve(frame, method=args.method, max_iters=args.max_iters)
    
    print(f"Method: {args.method}")
    print(f"Initial entropy: {result['initial_entropy']:.4f}")
    print(f"Final entropy: {result['final_entropy']:.4f}")
    print(f"Delta E: {result['deltaE']:.4f}")
    print(f"Steps: {result['steps']}")
    print(f"Time: {result['compute_ms']:.2f}ms")
    print(f"Converged: {'✓' if result['converged'] else '✗'}")
