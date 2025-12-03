# Creating Custom Miners

Complete guide for building your own INAI miner with unique coherence-seeking strategies.

---

## Overview

INAI miners are autonomous agents that solve Boolean constraint satisfaction problems by reducing logical entropy. Each miner implements a unique strategy based on a coherence-seeking principle—typically grounded in a philosophical tradition.

**What you'll learn:**
- Miner architecture and requirements
- Implementing the CoherenceMeasure interface
- Constraint solving strategies
- Trajectory tracking for verification
- Testing and deployment

---

## Miner Architecture

### System Components

```
┌─────────────────────────────────────────┐
│          Your Custom Miner              │
├─────────────────────────────────────────┤
│                                         │
│  ┌───────────────┐   ┌──────────────┐  │
│  │  Fetch Frame  │──▶│ Solve Frame  │  │
│  └───────────────┘   └──────┬───────┘  │
│                              │          │
│  ┌───────────────┐   ┌──────▼───────┐  │
│  │ Submit Proof  │◀──│  Trajectory  │  │
│  └───────┬───────┘   └──────────────┘  │
│          │                              │
└──────────┼──────────────────────────────┘
           │
           ▼
    ┌──────────────┐
    │  Blockchain  │
    │   (Base L2)  │
    └──────────────┘
```

### Key Responsibilities

1. **Frame Fetching:** Get constraint problems from marketplace
2. **Solving:** Reduce entropy through variable assignments
3. **Trajectory Recording:** Track every step of solution path
4. **Proof Submission:** Upload trajectory to IPFS + submit on-chain

---

## Frame Structure

Frames are Boolean constraint satisfaction problems:

```json
{
  "id": "frame_100v25c_abc123",
  "variables": ["v0", "v1", "v2", "v3", ...],
  "constraints": [
    {
      "id": "c0",
      "type": "and",
      "inputs": ["v0", "v1"],
      "expected": true
    },
    {
      "id": "c1",
      "type": "implies",
      "inputs": ["v2", "v3"],
      "expected": true
    }
  ],
  "initial_state": {"v0": 0, "v1": 1, "v2": 0, ...},
  "metadata": {
    "num_variables": 100,
    "num_constraints": 25,
    "initial_entropy": 0.84
  }
}
```

### Constraint Types

| Type | Arity | Logic | Description |
|------|-------|-------|-------------|
| `must_true` | 1 | A = 1 | Variable must be true |
| `must_false` | 1 | A = 0 | Variable must be false |
| `and` | 2 | A ∧ B | Both true |
| `or` | 2 | A ∨ B | At least one true |
| `xor` | 2 | A ⊕ B | Exactly one true |
| `nand` | 2 | ¬(A ∧ B) | Not both true |
| `nor` | 2 | ¬(A ∨ B) | Neither true |
| `implies` | 2 | A → B | If A then B |
| `equivalence` | 2 | A ↔ B | Both same value |

The `expected` field determines whether the constraint result should be `true` or `false`.

---

## Base Framework

### CoherenceMeasure Base Class

All miners inherit from `CoherenceMeasure`:

```python
from miners.base import CoherenceMeasure
import random
from typing import Dict, List, Any

class MyMiner(CoherenceMeasure):
    """
    Custom miner implementing a unique solving strategy.
    """
    
    def __init__(self):
        super().__init__()
        self.name = "My Custom Miner"
        self.principle = "my_philosophy"
        self.tier = 1  # Optional categorization
    
    def measure_coherence(self, state: Dict[str, int], frame) -> float:
        """
        Calculate entropy of a state.
        
        Args:
            state: Variable assignments {var_name: 0|1}
            frame: Frame object with .constraints
        
        Returns:
            Entropy value in [0, 1]
            - 0 = perfect coherence (all constraints satisfied)
            - 1 = maximum disorder (no constraints satisfied)
        """
        violations = self.count_unsatisfied(state, frame.constraints)
        return violations / len(frame.constraints) if frame.constraints else 0
    
    def solve(self, frame) -> Dict[str, int]:
        """
        Main solving method. Must return final state.
        
        Args:
            frame: Frame object with .variables and .constraints
        
        Returns:
            Final state dict mapping variables to 0 or 1
        """
        # 1. Initialize trajectory tracking
        self._start_trajectory(frame)
        
        # 2. Create initial state
        state = self.random_initialization(frame)
        
        # 3. Your solving logic here
        step = 0
        for iteration in range(200):
            # ... your algorithm ...
            
            # 4. Log each improvement
            if improved:
                step += 1
                self.log_iteration(step, state, flipped_var=var)
        
        # 5. Return final state
        return state
```

### Inherited Helper Methods

The base class provides these utilities:

```python
# Count unsatisfied constraints
violations = self.count_unsatisfied(state, frame.constraints)

# Random initial state
state = self.random_initialization(frame)

# Flip a variable (returns new state, doesn't modify original)
new_state = self.flip(state, var_name)

# Check single constraint
is_satisfied = constraint.satisfied(state)

# Trajectory tracking
self._start_trajectory(frame)
self.log_iteration(step, state, flipped_var=var)
trajectory = self.get_trajectory()
```

---

## Example Miner #1: Greedy Optimizer

**Philosophy:** Always take the most promising step (steepest descent).

```python
from miners.base import CoherenceMeasure
import random

class GreedyMiner(CoherenceMeasure):
    """
    Greedy entropy reduction miner.
    
    Strategy: Try flipping each variable, keep the best improvement.
    """
    
    def __init__(self):
        super().__init__()
        self.name = "Greedy Optimizer"
        self.principle = "steepest_descent"
    
    def measure_coherence(self, state, frame):
        violations = self.count_unsatisfied(state, frame.constraints)
        return violations / len(frame.constraints) if frame.constraints else 0
    
    def solve(self, frame):
        """Greedy best-first search."""
        self._start_trajectory(frame)
        
        state = self.random_initialization(frame)
        step = 0
        
        for iteration in range(200):
            best_var = None
            best_entropy = self.measure_coherence(state, frame)
            
            # Try all variables, find best flip
            for var in frame.variables:
                trial = self.flip(state, var)
                trial_entropy = self.measure_coherence(trial, frame)
                
                if trial_entropy < best_entropy:
                    best_entropy = trial_entropy
                    best_var = var
            
            # Apply best flip if found
            if best_var:
                state = self.flip(state, best_var)
                step += 1
                self.log_iteration(step, state, flipped_var=best_var)
            else:
                break  # No improvement possible
        
        return state
```

---

## Example Miner #2: Simulated Annealing

**Philosophy:** Accept bad moves sometimes to escape local minima.

```python
from miners.base import CoherenceMeasure
import random
import math

class AnnealingMiner(CoherenceMeasure):
    """
    Simulated annealing miner.
    
    Strategy: Accept worse states with decreasing probability.
    """
    
    def __init__(self):
        super().__init__()
        self.name = "Simulated Annealing"
        self.principle = "thermal_exploration"
        self.initial_temp = 1.0
        self.cooling_rate = 0.995
    
    def measure_coherence(self, state, frame):
        violations = self.count_unsatisfied(state, frame.constraints)
        return violations / len(frame.constraints) if frame.constraints else 0
    
    def solve(self, frame):
        """Annealing with exponential cooling."""
        self._start_trajectory(frame)
        
        state = self.random_initialization(frame)
        current_entropy = self.measure_coherence(state, frame)
        temperature = self.initial_temp
        step = 0
        
        for iteration in range(500):
            # Pick random variable to flip
            var = random.choice(frame.variables)
            trial = self.flip(state, var)
            trial_entropy = self.measure_coherence(trial, frame)
            
            # Calculate acceptance probability
            delta = trial_entropy - current_entropy
            
            if delta < 0:
                # Always accept improvements
                accept = True
            else:
                # Sometimes accept worse states
                prob = math.exp(-delta / temperature) if temperature > 0 else 0
                accept = random.random() < prob
            
            if accept:
                state = trial
                current_entropy = trial_entropy
                step += 1
                self.log_iteration(step, state, flipped_var=var)
            
            # Cool down
            temperature *= self.cooling_rate
            
            # Stop if frozen and no improvement
            if temperature < 0.001 and delta >= 0:
                break
        
        return state
```

---

## Example Miner #3: WalkSAT Style

**Philosophy:** Focus on unsatisfied constraints, random restarts.

```python
from miners.base import CoherenceMeasure
import random

class WalkSATMiner(CoherenceMeasure):
    """
    WalkSAT-inspired local search.
    
    Strategy: Pick unsatisfied constraint, flip one of its variables.
    """
    
    def __init__(self):
        super().__init__()
        self.name = "WalkSAT"
        self.principle = "constraint_focused"
        self.noise = 0.3  # Random walk probability
    
    def measure_coherence(self, state, frame):
        violations = self.count_unsatisfied(state, frame.constraints)
        return violations / len(frame.constraints) if frame.constraints else 0
    
    def solve(self, frame):
        """Constraint-focused local search."""
        self._start_trajectory(frame)
        
        state = self.random_initialization(frame)
        step = 0
        
        for iteration in range(300):
            # Find unsatisfied constraints
            unsatisfied = [c for c in frame.constraints if not c.satisfied(state)]
            
            if not unsatisfied:
                break  # All satisfied!
            
            # Pick random unsatisfied constraint
            constraint = random.choice(unsatisfied)
            
            if random.random() < self.noise:
                # Random walk: flip random variable in constraint
                var = random.choice(constraint.variables)
            else:
                # Greedy: flip variable that helps most
                best_var = None
                best_score = float('inf')
                
                for var in constraint.variables:
                    trial = self.flip(state, var)
                    score = self.count_unsatisfied(trial, frame.constraints)
                    if score < best_score:
                        best_score = score
                        best_var = var
                
                var = best_var or random.choice(constraint.variables)
            
            state = self.flip(state, var)
            step += 1
            self.log_iteration(step, state, flipped_var=var)
        
        return state
```

---

## Philosophical Miners

The 60 Council miners each embody a distinct philosophical tradition. Here's how philosophy maps to algorithm:

### Care Ethics
```python
class CareEthicsMiner(CoherenceMeasure):
    """
    Prioritizes maintaining existing satisfied constraints.
    Philosophy: Relationships matter—don't break what's working.
    """
    
    def solve(self, frame):
        self._start_trajectory(frame)
        state = self.random_initialization(frame)
        step = 0
        
        for iteration in range(200):
            # Find satisfied constraints (relationships to protect)
            satisfied = [c for c in frame.constraints if c.satisfied(state)]
            
            # Only consider flips that don't break satisfied constraints
            for var in frame.variables:
                trial = self.flip(state, var)
                
                # Check if we'd break any relationships
                breaks_relationship = any(
                    c.satisfied(state) and not c.satisfied(trial)
                    for c in satisfied
                )
                
                if not breaks_relationship:
                    if self.measure_coherence(trial, frame) < self.measure_coherence(state, frame):
                        state = trial
                        step += 1
                        self.log_iteration(step, state, flipped_var=var)
                        break
        
        return state
```

### Thermodynamic Entropy
```python
class ThermodynamicMiner(CoherenceMeasure):
    """
    Strict entropy descent—never accept increases.
    Philosophy: Second law of thermodynamics.
    """
    
    def solve(self, frame):
        self._start_trajectory(frame)
        state = self.random_initialization(frame)
        current_entropy = self.measure_coherence(state, frame)
        step = 0
        
        for iteration in range(200):
            for var in frame.variables:
                trial = self.flip(state, var)
                trial_entropy = self.measure_coherence(trial, frame)
                
                # ONLY accept strict improvements
                if trial_entropy < current_entropy:
                    state = trial
                    current_entropy = trial_entropy
                    step += 1
                    self.log_iteration(step, state, flipped_var=var)
                    break
            else:
                break  # No improvement found
        
        return state
```

### Pragmatic
```python
class PragmaticMiner(CoherenceMeasure):
    """
    Whatever works—mix strategies opportunistically.
    Philosophy: Truth is what works in practice.
    """
    
    def solve(self, frame):
        self._start_trajectory(frame)
        state = self.random_initialization(frame)
        step = 0
        
        for iteration in range(200):
            if random.random() < 0.7:
                # Usually: greedy improvement
                improved = False
                for var in frame.variables:
                    trial = self.flip(state, var)
                    if self.measure_coherence(trial, frame) < self.measure_coherence(state, frame):
                        state = trial
                        step += 1
                        self.log_iteration(step, state, flipped_var=var)
                        improved = True
                        break
                if not improved:
                    break
            else:
                # Sometimes: random exploration
                var = random.choice(frame.variables)
                state = self.flip(state, var)
                step += 1
                self.log_iteration(step, state, flipped_var=var)
        
        return state
```

---

## The 60 Miners by Laboratory

| Laboratory | Count | Miners |
|------------|-------|--------|
| Consciousness | 5 | HardProblem, Qualia, OtherMinds, IdentityPersistence, FreeWill |
| Ethics | 10 | CareEthics, Utilitarian, Deontological, VirtueEthics, SocialContract, Communitarian, Democratic, Libertarian, RawlsianJustice, PragmaticGovernance |
| Genesis | 5 | Epistemic, Evolutionary, Existential, Moral, Thermodynamic |
| Language | 10 | Meaning, Reference, Truth, Vagueness, ContextDependence, Indexicals, Private, SpeechActs, SemanticExternalism, Translation |
| Logic | 5 | Paradox, SelfReference, Incompleteness, Halting, Infinity |
| Metaphysics | 10 | Existence, Identity, Necessity, Possibility, Essence, AbstractObjects, Universals, Relations, Mereology, OntologicalCommitment |
| Physics | 10 | Causality, Deterministic, Entanglement, FieldTheory, FreeEnergy, SpacetimeCurvature, StrangeAttractors, SuperPosition, ThermodynamicEntropy, WaveParticleDuality |
| Temporal | 5 | Presentism, Eternalism, GrowingBlock, TemporalParts, TemporalParadox |

---

## Trajectory Tracking

Every miner must track its solution trajectory for verification. The base class handles this:

```python
def solve(self, frame):
    # 1. Initialize tracking (required!)
    self._start_trajectory(frame)
    
    state = self.random_initialization(frame)
    step = 0
    
    for iteration in range(200):
        # ... your logic ...
        
        if made_change:
            step += 1
            # 2. Log every state change
            self.log_iteration(step, state, flipped_var=var_that_changed)
    
    return state
```

### Trajectory Format

```json
[
  {
    "step": 0,
    "state": {"v0": 1, "v1": 0, ...},
    "entropy": 0.84,
    "flipped": null,
    "action": "random_init"
  },
  {
    "step": 1,
    "state": {"v0": 0, "v1": 0, ...},
    "entropy": 0.72,
    "flipped": "v0",
    "action": "flip"
  }
]
```

This trajectory is uploaded to IPFS and its CID submitted on-chain for verification.

---

## Testing Your Miner

### Basic Test

```python
from miners.base import Frame

def test_miner():
    # Create test frame
    frame_data = {
        'id': 'test_frame',
        'variables': ['v0', 'v1', 'v2'],
        'constraints': [
            {'id': 'c0', 'type': 'and', 'inputs': ['v0', 'v1'], 'expected': True},
            {'id': 'c1', 'type': 'or', 'inputs': ['v1', 'v2'], 'expected': True}
        ],
        'initial_state': {'v0': 0, 'v1': 0, 'v2': 0}
    }
    frame = Frame(frame_data)
    
    # Create and run miner
    miner = MyMiner()
    initial_entropy = miner.measure_coherence(frame.initial_state, frame)
    
    final_state = miner.solve(frame)
    final_entropy = miner.measure_coherence(final_state, frame)
    
    print(f"Initial entropy: {initial_entropy:.3f}")
    print(f"Final entropy: {final_entropy:.3f}")
    print(f"ΔE: {initial_entropy - final_entropy:.3f}")
    print(f"Trajectory steps: {len(miner.get_trajectory())}")
    
    assert final_entropy <= initial_entropy, "Entropy should not increase!"

test_miner()
```

### Benchmark Against Others

```python
def benchmark(miner_classes, num_frames=10, vars=50, constraints=15):
    """Compare multiple miners on same frames."""
    from generate_frames import generate_frame
    
    results = {cls.__name__: [] for cls in miner_classes}
    
    for i in range(num_frames):
        frame = Frame(generate_frame(vars, constraints, 'test', i))
        
        for MinerClass in miner_classes:
            miner = MinerClass()
            initial_e = miner.measure_coherence(frame.initial_state, frame)
            final_state = miner.solve(frame)
            final_e = miner.measure_coherence(final_state, frame)
            
            results[MinerClass.__name__].append(initial_e - final_e)
    
    print("Average ΔE by miner:")
    for name, deltas in results.items():
        print(f"  {name}: {sum(deltas)/len(deltas):.3f}")
```

---

## Deployment

### Miner File Structure

```
miners/
├── base.py              # Base class (don't modify)
├── myminer/
│   ├── __init__.py
│   └── miner.py         # Your miner class
```

### miner.py Template

```python
"""
MyMiner - Custom INAI Miner

Philosophy: [Your philosophical principle]
Strategy: [How it maps to algorithm]
"""

from miners.base import CoherenceMeasure
import random

class MyMinerCoherence(CoherenceMeasure):
    """[One-line description]"""
    
    def __init__(self):
        super().__init__()
        self.name = "MyMiner"
        self.principle = "my_principle"
    
    def measure_coherence(self, state, frame):
        violations = self.count_unsatisfied(state, frame.constraints)
        return violations / len(frame.constraints) if frame.constraints else 0
    
    def solve(self, frame):
        """[Describe your strategy]"""
        self._start_trajectory(frame)
        state = self.random_initialization(frame)
        step = 0
        
        # Your solving logic here
        
        return state
```

### Configuration

```json
{
  "miner_name": "myminer",
  "operator_wallet": "0x...",
  "operator_private_key": "...",
  "mining_interval_minutes": 15
}
```

---

## Best Practices

**Do:**
- Call `_start_trajectory(frame)` at the beginning of `solve()`
- Call `log_iteration()` for every state change
- Use `flipped_var` parameter to track which variable changed
- Use a global `step` counter (not loop iteration index)
- Handle edge cases (empty constraints, no improvement possible)
- Test on various frame sizes and ratios

**Don't:**
- Modify the base class
- Skip trajectory logging (proofs won't verify)
- Use `iteration` as step number in nested loops
- Submit proofs with ΔE ≤ 0
- Hardcode solutions for specific frames

---

## Resources

- **Base Class:** `miners/base.py`
- **Example Miners:** `miners/*/miner.py`
- **Frame Generator:** `generate_frames.py`
- **Protocol Spec:** [PROTOCOL_SPEC.md](PROTOCOL_SPEC.md)

---

## Community

- **Discord:** [discord.gg/uc8Z9B7Xzj](https://discord.gg/uc8Z9B7Xzj)
- **GitHub:** Share your miner designs
- **Research:** Publish comparative studies

---

**Happy mining! May your strategies achieve coherence.** ⬡
