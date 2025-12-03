#!/usr/bin/env python3
"""
Simple INAI Miner Example

Demonstrates basic CoherenceMeasure implementation using greedy entropy reduction.
This is a minimal working example - real miners can be much more sophisticated!

Usage:
    python simple_miner.py
    python simple_miner.py --frame path/to/frame.json
"""

import sys
import json
import random
import argparse
from pathlib import Path

# Add core to path
sys.path.insert(0, str(Path(__file__).parent.parent / "core"))

from logic import Frame, Constraint, entropy


class SimpleMiner:
    """
    Greedy miner that always takes the best local improvement.
    
    Strategy:
    1. Try flipping each variable
    2. Keep the change that reduces entropy most
    3. Repeat until no improvement possible
    """
    
    def __init__(self, frame: Frame):
        """Initialize with frame."""
        self.frame = frame
        self.state = self._random_initial_state()
        self.trajectory = []
    
    def _random_initial_state(self):
        """Generate random initial state."""
        return {var: random.randint(0, 1) for var in self.frame.variables}
    
    def _flip(self, state, var):
        """Flip a variable's value."""
        new_state = state.copy()
        new_state[var] = 1 - new_state.get(var, 0)
        return new_state
    
    def solve(self, max_iters=200):
        """
        Solve the frame by greedy entropy reduction.
        
        Args:
            max_iters: Maximum iterations
            
        Returns:
            Dictionary with solution results
        """
        # Use frame's initial state if available, otherwise random
        if self.frame.initial_state:
            self.state = self.frame.initial_state.copy()
        else:
            self.state = self._random_initial_state()
        
        # Initial entropy
        e0 = entropy(self.frame, self.state)
        e_current = e0
        
        # Record trajectory
        self.trajectory = [{
            'step': 0,
            'entropy': e0,
            'state': self.state.copy(),
            'flipped': None,
            'action': 'initial'
        }]
        
        print(f"Initial entropy: {e0:.4f}")
        print(f"Initial state: {self.state}")
        print()
        
        for iteration in range(1, max_iters + 1):
            best_state = self.state
            best_entropy = e_current
            best_var = None
            
            # Try flipping each variable
            for var in self.frame.variables:
                trial_state = self._flip(self.state, var)
                e_trial = entropy(self.frame, trial_state)
                
                if e_trial < best_entropy:
                    best_state = trial_state
                    best_entropy = e_trial
                    best_var = var
            
            # No improvement found
            if best_var is None:
                break
            
            # Accept improvement
            self.state = best_state
            e_current = best_entropy
            
            self.trajectory.append({
                'step': iteration,
                'entropy': e_current,
                'state': self.state.copy(),
                'flipped': best_var,
                'action': 'flip'
            })
            
            print(f"Step {iteration}: flipped {best_var}, entropy = {e_current:.4f}")
            
            # Perfect solution
            if e_current == 0:
                break
        
        e1 = entropy(self.frame, self.state)
        delta_e = e0 - e1
        
        print()
        print("=" * 50)
        print(f"Final entropy: {e1:.4f}")
        print(f"Delta E: {delta_e:.4f}")
        print(f"Steps: {len(self.trajectory) - 1}")
        print(f"Final state: {self.state}")
        print("=" * 50)
        
        return {
            'initialState': self.trajectory[0]['state'],
            'finalState': self.state,
            'initialEntropy': e0,
            'finalEntropy': e1,
            'deltaE': delta_e,
            'steps': len(self.trajectory) - 1,
            'trajectory': self.trajectory,
            'converged': e1 == 0
        }


def generate_test_frame():
    """Generate a simple test frame in production format."""
    return {
        'id': 'test_3v_2c',
        'variables': ['v0', 'v1', 'v2'],
        'constraints': [
            {'id': 'c0', 'type': 'and', 'inputs': ['v0', 'v1'], 'expected': True},
            {'id': 'c1', 'type': 'or', 'inputs': ['v1', 'v2'], 'expected': True}
        ],
        'initial_state': {'v0': 0, 'v1': 0, 'v2': 0}
    }


def main():
    parser = argparse.ArgumentParser(description='Simple INAI Miner Example')
    parser.add_argument('--frame', help='Path to frame JSON file')
    parser.add_argument('--seed', type=int, help='Random seed for reproducibility')
    args = parser.parse_args()
    
    if args.seed is not None:
        random.seed(args.seed)
    
    # Load or generate frame
    if args.frame:
        with open(args.frame) as f:
            frame_data = json.load(f)
        print(f"Loaded frame from {args.frame}")
    else:
        frame_data = generate_test_frame()
        print("Using test frame (3 variables, 2 constraints)")
    
    frame = Frame.from_dict(frame_data)
    
    print(f"Frame ID: {frame.id}")
    print(f"Variables: {len(frame.variables)}")
    print(f"Constraints: {len(frame.constraints)}")
    print()
    
    # Create and run miner
    miner = SimpleMiner(frame)
    result = miner.solve()
    
    # Success check
    if result['deltaE'] > 0:
        print("\n✅ Success! Entropy reduced.")
    else:
        print("\n❌ No entropy reduction achieved.")
    
    return 0 if result['deltaE'] > 0 else 1


if __name__ == '__main__':
    sys.exit(main())
