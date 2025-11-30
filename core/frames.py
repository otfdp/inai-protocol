"""
INAI Frame Generator
Generates random logic frames with configurable size and constraint density
"""

import json
import argparse
import random
from pathlib import Path

GATE_TYPES = ["NOT", "AND", "OR", "XOR"]

def make_frame(n_vars: int, constraints_per_var: int, idx: int) -> dict:
    """
    Generate a random logic frame
    
    Args:
        n_vars: Number of variables in the frame
        constraints_per_var: Number of gate constraints per variable
        idx: Index for unique frame ID
    
    Returns:
        Dictionary with frame structure
    """
    vars_ = [f"v{i}" for i in range(n_vars)]
    gates = []
    
    for v in vars_:
        for _ in range(constraints_per_var):
            gate_type = random.choice(GATE_TYPES)
            
            if gate_type == "NOT":
                # NOT gate: single input
                gates.append({
                    "type": "NOT",
                    "inA": random.choice(vars_),
                    "out": v
                })
            else:
                # Binary gates: two inputs
                a = random.choice(vars_)
                b = random.choice(vars_)
                gates.append({
                    "type": gate_type,
                    "inA": a,
                    "inB": b,
                    "out": v
                })
    
    return {
        "id": f"frame_{n_vars}v_{constraints_per_var}c_{idx}",
        "vars": vars_,
        "gates": gates
    }

def main():
    parser = argparse.ArgumentParser(description="Generate INAI logic frames")
    parser.add_argument("--out", required=True, help="Output directory")
    parser.add_argument("--sizes", nargs="+", type=int, default=[10, 50, 100, 200],
                       help="Frame sizes (number of variables)")
    parser.add_argument("--cpervar", type=int, default=3,
                       help="Constraints per variable (gate density)")
    parser.add_argument("--count", type=int, default=10,
                       help="Number of frames to generate per size")
    
    args = parser.parse_args()
    
    # Create output directory
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    
    # Generate frames
    total = 0
    for size in args.sizes:
        for i in range(args.count):
            frame = make_frame(size, args.cpervar, i)
            
            # Save to JSON
            filename = f"{frame['id']}.json"
            filepath = out_dir / filename
            filepath.write_text(json.dumps(frame, indent=2), encoding="utf-8")
            
            print(filepath)
            total += 1
    
    print(f"\n✓ Generated {total} frames in {out_dir}")

if __name__ == "__main__":
    main()
