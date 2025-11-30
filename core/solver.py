"""
INAI Solver
Implements entropy reduction algorithms (greedy and random heuristics)
"""

from __future__ import annotations
import random
import time
from typing import Dict, Optional, List
from logic import Frame, entropy

Bit = int

def random_initial(frame: Frame, unknown_ratio: float = 0.33) -> Dict[str, Optional[Bit]]:
    """
    Generate a random initial state with some undefined variables
    
    Args:
        frame: The logic frame
        unknown_ratio: Probability that a variable starts undefined
    
    Returns:
        Initial state dictionary
    """
    state = {}
    for v in frame.vars:
        if random.random() < unknown_ratio:
            state[v] = None
        else:
            state[v] = random.randint(0, 1)
    return state

def mutate_bit(v: Optional[Bit]) -> Optional[Bit]:
    """
    Mutate a bit value
    - None -> random 0 or 1
    - 0 -> 1
    - 1 -> 0
    """
    if v is None:
        return random.randint(0, 1)
    return v ^ 1  # Flip the bit

def solve(
    frame: Frame,
    heuristic: str = "greedy",
    max_iters: int = 200,
    eps: float = 1e-3,
    record: bool = False
) -> dict:
    """
    Solve a frame by reducing entropy
    
    Args:
        frame: The logic frame to solve
        heuristic: "greedy" or "random"
        max_iters: Maximum iterations before stopping
        eps: Stop if entropy < eps
        record: Whether to record entropy history
    
    Returns:
        Dictionary with solution results
    """
    # Initialize random state
    state = random_initial(frame)
    e0 = entropy(frame, state)
    e_prev = e0
    
    iters = 0
    accepted = 0
    history: List[float] = [e0] if record else []
    
    t0 = time.perf_counter()
    
    while iters < max_iters:
        improved = False
        
        # Try mutating each variable
        for v in frame.vars:
            trial = dict(state)
            trial[v] = mutate_bit(trial[v])
            
            e_trial = entropy(frame, trial)
            delta_e = e_prev - e_trial
            
            if heuristic == "greedy":
                # Accept only improvements
                if delta_e > 0:
                    state = trial
                    e_prev = e_trial
                    accepted += 1
                    improved = True
                    
            elif heuristic == "random":
                # Stochastic acceptance
                if delta_e > 0 and random.random() < 0.5:
                    state = trial
                    e_prev = e_trial
                    accepted += 1
                    improved = True
                elif delta_e <= 0 and random.random() < 0.1:
                    # Sometimes accept bad moves (for exploration)
                    state = trial
                    e_prev = e_trial
            else:
                raise ValueError(f"Unknown heuristic: {heuristic}")
        
        iters += 1
        if record:
            history.append(e_prev)
        
        # Stop if no improvement or entropy is very low
        if not improved or e_prev < eps:
            break
    
    t1 = time.perf_counter()
    
    return {
        "state0_entropy": e0,
        "state1_entropy": e_prev,
        "deltaE": e0 - e_prev,
        "iters": iters,
        "accepted": accepted,
        "compute_ms": (t1 - t0) * 1000.0,
        "final_state": state,
        "history": history,
    }
