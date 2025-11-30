"""
INAI Logic Engine
Defines the core logical structures and operations
"""

from __future__ import annotations
from dataclasses import dataclass
from typing import List, Dict, Optional

Bit = int  # 0 or 1

@dataclass
class Gate:
    """
    Represents a logic gate constraint
    """
    type: str  # "NOT", "AND", "OR", "XOR"
    out: str   # Output variable
    inA: str   # First input variable
    inB: Optional[str] = None  # Second input (None for NOT gates)

@dataclass
class Frame:
    """
    Represents a logic frame - a collection of variables and gate constraints
    """
    id: str
    vars: List[str]
    gates: List[Gate]

def eval_gate(gate: Gate, state: Dict[str, Optional[Bit]]) -> Optional[Bit]:
    """
    Evaluate a gate given the current variable state
    
    Args:
        gate: The gate to evaluate
        state: Current variable assignments (0, 1, or None for undefined)
    
    Returns:
        The output value (0, 1, or None if inputs are undefined)
    """
    a = state.get(gate.inA, None)
    b = state.get(gate.inB, None) if gate.inB is not None else None
    
    if gate.type == "NOT":
        if a is None:
            return None
        return a ^ 1  # Bitwise XOR with 1 = NOT
    
    if gate.type == "AND":
        if a is None or b is None:
            return None
        return a & b
    
    if gate.type == "OR":
        if a is None or b is None:
            return None
        return a | b
    
    if gate.type == "XOR":
        if a is None or b is None:
            return None
        return a ^ b
    
    raise ValueError(f"Unknown gate type: {gate.type}")

def entropy(frame: Frame, state: Dict[str, Optional[Bit]]) -> float:
    """
    Calculate the entropy of a frame given a variable state
    
    Entropy = 1 - (satisfied_constraints / total_constraints)
    
    E = 0 means all constraints satisfied (perfect coherence)
    E = 1 means no constraints satisfied (maximum disorder)
    
    Args:
        frame: The logic frame
        state: Current variable assignments
    
    Returns:
        Entropy value in range [0, 1]
    """
    total = len(frame.gates)
    if total == 0:
        return 0.0
    
    satisfied = 0
    for gate in frame.gates:
        # Evaluate what the output should be
        want = eval_gate(gate, state)
        # Check what the output actually is
        cur = state.get(gate.out, None)
        
        # Skip if either is undefined
        if want is None or cur is None:
            continue
        
        # Count as satisfied if they match
        if want == cur:
            satisfied += 1
    
    return 1.0 - (satisfied / total)
