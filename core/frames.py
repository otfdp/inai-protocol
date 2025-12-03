"""
INAI Frame Generator
Generates random logic frames in production format

Production format:
{
    "id": "frame_8v9c_001",
    "variables": ["v0", "v1", ...],
    "constraints": [
        {"type": "and", "inputs": ["v0", "v1"], "expected": true},
        ...
    ],
    "initial_state": {"v0": 0, "v1": 1, ...}
}
"""

import json
import argparse
import random
from pathlib import Path
from typing import List, Dict, Any

# Available constraint types
GATE_TYPES = [
    'and', 'or', 'xor', 'nand', 'nor',
    'implication', 'reverse_implication', 'equivalence',
    'not', 'must_true', 'must_false',
    'must_a', 'not_a', 'must_b', 'not_b',
    'a_and_not_b', 'not_a_and_b'
]

# Binary gates (need 2 inputs)
BINARY_GATES = [
    'and', 'or', 'xor', 'nand', 'nor',
    'implication', 'reverse_implication', 'equivalence',
    'a_and_not_b', 'not_a_and_b'
]

# Unary gates (need 1 input)
UNARY_GATES = [
    'not', 'must_true', 'must_false', 'must_a', 'not_a'
]


def make_constraint(variables: List[str], gate_type: str = None) -> Dict[str, Any]:
    """
    Generate a random constraint.
    
    Args:
        variables: List of variable names to choose from
        gate_type: Specific gate type, or None for random
    
    Returns:
        Constraint dictionary
    """
    if gate_type is None:
        gate_type = random.choice(GATE_TYPES)
    
    if gate_type in BINARY_GATES:
        inputs = random.sample(variables, min(2, len(variables)))
        if len(inputs) < 2:
            inputs = [inputs[0], inputs[0]]
    else:
        inputs = [random.choice(variables)]
    
    # Random expected value
    expected = random.choice([True, False])
    
    return {
        'type': gate_type,
        'inputs': inputs,
        'expected': expected
    }


def make_frame(n_vars: int, n_constraints: int, idx: int, prefix: str = "frame") -> Dict[str, Any]:
    """
    Generate a random logic frame.
    
    Args:
        n_vars: Number of variables
        n_constraints: Number of constraints
        idx: Index for unique frame ID
        prefix: ID prefix
    
    Returns:
        Frame dictionary
    """
    variables = [f"v{i}" for i in range(n_vars)]
    constraints = [make_constraint(variables) for _ in range(n_constraints)]
    
    # Random initial state
    initial_state = {v: random.randint(0, 1) for v in variables}
    
    return {
        'id': f"{prefix}_{n_vars}v{n_constraints}c_{idx:03d}",
        'variables': variables,
        'constraints': constraints,
        'initial_state': initial_state,
        'metadata': {
            'num_variables': n_vars,
            'num_constraints': n_constraints
        }
    }


def make_2var_frame(constraint_types: List[str], idx: int) -> Dict[str, Any]:
    """
    Generate a 2-variable frame with specific constraint types.
    Used for the canonical 2v library.
    
    Args:
        constraint_types: List of constraint type strings
        idx: Frame index
    
    Returns:
        Frame dictionary
    """
    variables = ['v0', 'v1']
    constraints = []
    
    for ctype in constraint_types:
        # For 2v frames, use both variables for binary gates
        if ctype in BINARY_GATES:
            inputs = ['v0', 'v1']
        else:
            inputs = ['v0']
        
        constraints.append({
            'type': ctype,
            'inputs': inputs,
            'expected': True  # Canonical frames use expected=True
        })
    
    return {
        'id': f"2v{len(constraints)}c_{idx:06d}",
        'variables': variables,
        'constraints': constraints,
        'initial_state': {'v0': 0, 'v1': 0},
        'metadata': {
            'canonical': True,
            'num_variables': 2,
            'num_constraints': len(constraints)
        }
    }


def main():
    parser = argparse.ArgumentParser(description="Generate INAI logic frames")
    parser.add_argument("--out", required=True, help="Output directory")
    parser.add_argument("--vars", type=int, default=8, help="Number of variables")
    parser.add_argument("--constraints", type=int, default=10, help="Number of constraints")
    parser.add_argument("--count", type=int, default=10, help="Number of frames to generate")
    parser.add_argument("--prefix", default="frame", help="Frame ID prefix")
    parser.add_argument("--seed", type=int, help="Random seed")
    
    args = parser.parse_args()
    
    if args.seed is not None:
        random.seed(args.seed)
    
    # Create output directory
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    
    # Generate frames
    for i in range(args.count):
        frame = make_frame(args.vars, args.constraints, i, args.prefix)
        
        filename = f"{frame['id']}.json"
        filepath = out_dir / filename
        filepath.write_text(json.dumps(frame, indent=2), encoding="utf-8")
        
        print(f"✓ {filepath}")
    
    print(f"\n✓ Generated {args.count} frames in {out_dir}")


if __name__ == "__main__":
    main()
