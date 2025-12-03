"""
INAI Logic Engine
Defines the core logical structures and operations

Production format uses:
- type: lowercase gate type ('and', 'or', 'not', 'xor', etc.)
- inputs: list of variable names ['v0', 'v1']
- expected: boolean - what the constraint should evaluate to
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any

Bit = int  # 0 or 1


@dataclass
class Constraint:
    """
    Represents a logic constraint in production format.
    
    Example:
        {"type": "and", "inputs": ["v0", "v1"], "expected": True}
    """
    type: str
    inputs: List[str]
    expected: bool = True
    id: Optional[str] = None
    
    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> Constraint:
        """Create Constraint from dictionary."""
        return cls(
            type=d.get('type', 'unknown').lower(),
            inputs=d.get('inputs', d.get('variables', [])),
            expected=d.get('expected', True),
            id=d.get('id')
        )
    
    def evaluate(self, state: Dict[str, Bit]) -> bool:
        """
        Evaluate the raw gate logic.
        
        Args:
            state: Variable assignments {var_name: 0 or 1}
        
        Returns:
            Raw boolean result of gate evaluation
        """
        vals = [state.get(v, 0) for v in self.inputs]
        if not vals:
            return False
        
        a = vals[0] if len(vals) > 0 else 0
        b = vals[1] if len(vals) > 1 else 0
        
        t = self.type
        
        if t == 'not': return a == 0
        elif t == 'must_true': return a == 1
        elif t == 'must_false': return a == 0
        elif t == 'must_a': return a == 1
        elif t == 'not_a': return a == 0
        elif t == 'must_b': return b == 1
        elif t == 'not_b': return b == 0
        elif t == 'and': return all(v == 1 for v in vals)
        elif t == 'or': return any(v == 1 for v in vals)
        elif t == 'xor': return sum(vals) == 1
        elif t == 'nand': return not all(v == 1 for v in vals)
        elif t == 'nor': return all(v == 0 for v in vals)
        elif t in ['implication', 'implies']: return not (a == 1 and b == 0)
        elif t == 'reverse_implication': return not (b == 1 and a == 0)
        elif t in ['equivalence', 'iff', 'xnor']:
            if len(vals) >= 2:
                return all(v == vals[0] for v in vals)
            return True
        elif t == 'a_and_not_b': return a == 1 and b == 0
        elif t == 'not_a_and_b': return a == 0 and b == 1
        else: return True
    
    def satisfied(self, state: Dict[str, Bit]) -> bool:
        """
        Check if constraint is satisfied.
        Compares evaluation result to expected value.
        
        Args:
            state: Variable assignments
        
        Returns:
            True if constraint satisfied
        """
        return self.evaluate(state) == self.expected


@dataclass
class Frame:
    """
    Represents a logic frame - variables and constraints.
    
    Example JSON:
        {
            "id": "test_2v3c_001",
            "variables": ["v0", "v1"],
            "constraints": [
                {"type": "and", "inputs": ["v0", "v1"], "expected": true},
                {"type": "or", "inputs": ["v0", "v1"], "expected": true}
            ],
            "initial_state": {"v0": 0, "v1": 0}
        }
    """
    id: str
    variables: List[str]
    constraints: List[Constraint]
    initial_state: Dict[str, Bit] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> Frame:
        """Create Frame from dictionary."""
        constraints = [
            Constraint.from_dict(c) if isinstance(c, dict) else c
            for c in d.get('constraints', [])
        ]
        return cls(
            id=d.get('id', 'unknown'),
            variables=d.get('variables', d.get('vars', [])),
            constraints=constraints,
            initial_state=d.get('initial_state', {}),
            metadata=d.get('metadata', {})
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert Frame to dictionary."""
        return {
            'id': self.id,
            'variables': self.variables,
            'constraints': [
                {
                    'type': c.type,
                    'inputs': c.inputs,
                    'expected': c.expected
                }
                for c in self.constraints
            ],
            'initial_state': self.initial_state,
            'metadata': self.metadata
        }


def entropy(frame: Frame, state: Dict[str, Bit]) -> float:
    """
    Calculate entropy of a state.
    
    Entropy = unsatisfied_constraints / total_constraints
    
    E = 0 means all constraints satisfied (perfect coherence)
    E = 1 means no constraints satisfied (maximum disorder)
    
    Args:
        frame: The logic frame
        state: Variable assignments
    
    Returns:
        Entropy value in range [0, 1]
    """
    if not frame.constraints:
        return 0.0
    
    violations = sum(1 for c in frame.constraints if not c.satisfied(state))
    return violations / len(frame.constraints)


def count_violations(frame: Frame, state: Dict[str, Bit]) -> int:
    """Count number of unsatisfied constraints."""
    return sum(1 for c in frame.constraints if not c.satisfied(state))


def is_coherent(frame: Frame, state: Dict[str, Bit]) -> bool:
    """Check if state satisfies all constraints."""
    return all(c.satisfied(state) for c in frame.constraints)
