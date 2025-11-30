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
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.logic import Frame, Gate, entropy, eval_gate


class SimpleMiner:
    """
    Greedy miner that always takes the best local improvement.
    
    Strategy:
    1. Try flipping each variable
    2. Keep the change that reduces entropy most
    3. Repeat until no improvement possible
    """
    
    def __init__(self, frame_data):
        """Initialize with frame data."""
        self.frame = Frame(
            id=frame_data['id'],
            vars=frame_data['vars'],
            gates=[Gate(**g) for g in frame_data['gates']]
        )
        self.state = self._random_initial_state()
        self.trajectory = []
    
    def _random_initial_state(self):
        """Generate random initial state with some undefined variables."""
        state = {}
        for var in self.frame.vars:
            if random.random() < 0.33:  # 33% chance of undefined
                state[var] = None
            else:
                state[var] = random.randint(0, 1)
        return state
    
    def _flip_bit(self, bit):
        """Flip a bit (or make defined if None)."""
        if bit is None:
            return random.randint(0, 1)
        return 1 - bit
    
    def solve(self, max_iters=200, eps=1e-3):
        """
        Solve the frame by greedy entropy reduction.
        
        Args:
            max_iters: Maximum iterations
            eps: Stop if entropy < eps
            
        Returns:
            Dictionary with solution results
        """
        # Initial entropy
        e0 = entropy(self.frame, self.state)
        e_prev = e0
        
        # Record trajectory
        self.trajectory = [{'step': 0, 'entropy': e0, 'state': dict(self.state)}]
        
        print(f"Initial entropy: {e0:.4f}")
        print(f"Initial state: {self.state}")
        print()
        
        for iteration in range(max_iters):
            best_state = dict(self.state)
            best_entropy = e_prev
            improved = False
            
            # Try flipping each variable
            for var in self.frame.vars:
                trial_state = dict(self.state)
                trial_state[var] = self._flip_bit(trial_state[var])
                
                e_trial = entropy(self.frame, trial_state)
                
                # Keep if better
                if e_trial < best_entropy:
                    best_state = trial_state
                    best_entropy = e_trial
                    improved = True
            
            # Update state if improvement found
            if improved:
                self.state = best_state
                e_prev = best_entropy
                
                # Record step
                self.trajectory.append({
                    'step': iteration + 1,
                    'entropy': e_prev,
                    'state': dict(self.state)
                })
                
                print(f"Step {iteration + 1}: entropy = {e_prev:.4f}")
            
            # Stop if converged
            if not improved or e_prev < eps:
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
            'state0_entropy': e0,
            'state1_entropy': e1,
            'deltaE': delta_e,
            'iters': len(self.trajectory) - 1,
            'trajectory': self.trajectory,
            'final_state': self.state
        }


def generate_test_frame():
    """Generate a simple test frame."""
    return {
        'id': 'test_frame_3v_2c',
        'vars': ['v0', 'v1', 'v2'],
        'gates': [
            {'type': 'AND', 'inA': 'v0', 'inB': 'v1', 'out': 'v2'},
            {'type': 'OR', 'inA': 'v0', 'inB': 'v1', 'out': 'v2'}
        ]
    }


def main():
    parser = argparse.ArgumentParser(description='Simple INAI Miner Example')
    parser.add_argument('--frame', help='Path to frame JSON file')
    parser.add_argument('--seed', type=int, help='Random seed for reproducibility')
    args = parser.parse_args()
    
    # Set random seed if provided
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
    
    print(f"Frame ID: {frame_data['id']}")
    print(f"Variables: {len(frame_data['vars'])}")
    print(f"Constraints: {len(frame_data['gates'])}")
    print()
    
    # Create and run miner
    miner = SimpleMiner(frame_data)
    result = miner.solve()
    
    # Success check
    if result['deltaE'] > 0:
        print("\n✅ Success! Entropy reduced.")
    else:
        print("\n❌ No entropy reduction achieved.")
    
    return 0 if result['deltaE'] > 0 else 1


if __name__ == '__main__':
    sys.exit(main())
