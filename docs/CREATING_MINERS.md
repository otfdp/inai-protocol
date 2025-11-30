# Creating Custom Miners

Complete guide for building your own INAI miner with unique coherence-seeking strategies.

---

## Overview

INAI miners are autonomous agents that solve Boolean constraint satisfaction problems by reducing logical entropy. Each miner can implement a unique strategy based on any coherence-seeking principle.

**What you'll learn:**
- Miner architecture and requirements
- Implementing the base interface
- Constraint solving strategies
- Testing and optimization
- Deployment best practices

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
│  ┌───────────────┐           │          │
│  │ Submit Proof  │◀──────────┘          │
│  └───────┬───────┘                      │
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
3. **Trajectory Recording:** Track solution path
4. **Proof Submission:** Upload trajectory + submit on-chain

---

## Base Framework

### CoherenceMeasure Interface

All miners implement the `CoherenceMeasure` base class:

```python
from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any

class CoherenceMeasure(ABC):
    """
    Base class for all INAI miners.
    
    Implement evaluate(), step(), and solve() to create a custom miner.
    """
    
    def __init__(self, frame: Dict[str, Any]):
        """
        Initialize miner with a frame.
        
        Args:
            frame: Dictionary containing:
                - id: Frame identifier
                - vars: List of variable names
                - gates: List of gate constraints
        """
        self.frame = frame
        self.vars = frame['vars']
        self.gates = frame['gates']
        self.state = self._init_state()
        self.trajectory = []
    
    @abstractmethod
    def evaluate(self, state: Dict[str, Optional[int]]) -> float:
        """
        Evaluate entropy of a state.
        
        Args:
            state: Variable assignments {var_name: 0|1|None}
        
        Returns:
            Entropy value in [0, 1]
            - 0 = perfect coherence
            - 1 = maximum disorder
        """
        pass
    
    @abstractmethod
    def step(self, state: Dict[str, Optional[int]]) -> Dict[str, Optional[int]]:
        """
        Take one optimization step.
        
        Args:
            state: Current variable assignments
        
        Returns:
            New state after one step
        """
        pass
    
    def solve(self, max_iters: int = 200, eps: float = 1e-3) -> Dict[str, Any]:
        """
        Main solving loop.
        
        Args:
            max_iters: Maximum iterations
            eps: Stop if entropy < eps
        
        Returns:
            Solution dictionary with:
                - state0_entropy: Initial entropy
                - state1_entropy: Final entropy
                - deltaE: Entropy reduction
                - trajectory: Step-by-step path
                - iters: Iterations taken
        """
        e0 = self.evaluate(self.state)
        self.trajectory = [{'step': 0, 'entropy': e0, 'state': dict(self.state)}]
        
        for i in range(max_iters):
            # Take step
            new_state = self.step(self.state)
            e_new = self.evaluate(new_state)
            
            # Record
            self.trajectory.append({
                'step': i + 1,
                'entropy': e_new,
                'state': dict(new_state)
            })
            
            # Update if improved
            if e_new < self.evaluate(self.state):
                self.state = new_state
            
            # Stop if converged
            if e_new < eps:
                break
        
        e1 = self.evaluate(self.state)
        
        return {
            'state0_entropy': e0,
            'state1_entropy': e1,
            'deltaE': e0 - e1,
            'trajectory': self.trajectory,
            'iters': len(self.trajectory) - 1
        }
    
    def _init_state(self) -> Dict[str, Optional[int]]:
        """Initialize random state with some undefined variables."""
        import random
        state = {}
        for v in self.vars:
            if random.random() < 0.33:
                state[v] = None
            else:
                state[v] = random.randint(0, 1)
        return state
```

---

## Example Miner #1: Greedy Optimizer

**Philosophy:** Always take the most promising step (steepest descent).

```python
import random
from typing import Dict, Optional

class GreedyMiner(CoherenceMeasure):
    """
    Greedy entropy reduction miner.
    
    Strategy:
    - Try flipping each variable
    - Keep the change that reduces entropy most
    - Repeat until no improvement
    """
    
    def evaluate(self, state: Dict[str, Optional[int]]) -> float:
        """Calculate entropy as fraction of unsatisfied constraints."""
        total = len(self.gates)
        if total == 0:
            return 0.0
        
        satisfied = 0
        for gate in self.gates:
            if self._gate_satisfied(gate, state):
                satisfied += 1
        
        return 1.0 - (satisfied / total)
    
    def step(self, state: Dict[str, Optional[int]]) -> Dict[str, Optional[int]]:
        """Try all variable flips, keep best."""
        best_state = dict(state)
        best_entropy = self.evaluate(state)
        
        for var in self.vars:
            # Try flipping this variable
            trial = dict(state)
            trial[var] = self._flip(trial[var])
            
            e_trial = self.evaluate(trial)
            
            # Keep if better
            if e_trial < best_entropy:
                best_state = trial
                best_entropy = e_trial
        
        return best_state
    
    def _gate_satisfied(self, gate: Dict, state: Dict[str, Optional[int]]) -> bool:
        """Check if a gate constraint is satisfied."""
        a = state.get(gate['inA'])
        b = state.get(gate.get('inB')) if 'inB' in gate else None
        out = state.get(gate['out'])
        
        # Skip if any input/output is undefined
        if a is None or out is None:
            return False
        
        if gate['type'] == 'NOT':
            expected = 1 - a
        elif gate['type'] == 'AND':
            if b is None:
                return False
            expected = a & b
        elif gate['type'] == 'OR':
            if b is None:
                return False
            expected = a | b
        elif gate['type'] == 'XOR':
            if b is None:
                return False
            expected = a ^ b
        else:
            return False
        
        return out == expected
    
    def _flip(self, bit: Optional[int]) -> int:
        """Flip a bit (or make defined if None)."""
        if bit is None:
            return random.randint(0, 1)
        return 1 - bit
```

### Usage

```python
# Load frame
frame = {
    'id': 'test_frame',
    'vars': ['v0', 'v1', 'v2'],
    'gates': [
        {'type': 'AND', 'inA': 'v0', 'inB': 'v1', 'out': 'v2'},
        {'type': 'OR', 'inA': 'v0', 'inB': 'v1', 'out': 'v2'}
    ]
}

# Create miner
miner = GreedyMiner(frame)

# Solve
result = miner.solve(max_iters=100)

print(f"Initial entropy: {result['state0_entropy']:.3f}")
print(f"Final entropy: {result['state1_entropy']:.3f}")
print(f"Reduction: {result['deltaE']:.3f}")
print(f"Iterations: {result['iters']}")
```

---

## Example Miner #2: Simulated Annealing

**Philosophy:** Accept bad moves sometimes to escape local minima.

```python
import random
import math

class AnnealingMiner(CoherenceMeasure):
    """
    Simulated annealing miner.
    
    Strategy:
    - Accept improvements always
    - Accept worse states with decreasing probability
    - "Temperature" decreases over time
    """
    
    def __init__(self, frame, temp_start=1.0, temp_end=0.01, cooling_rate=0.95):
        super().__init__(frame)
        self.temp_start = temp_start
        self.temp_end = temp_end
        self.cooling_rate = cooling_rate
        self.temperature = temp_start
    
    def evaluate(self, state):
        """Same as GreedyMiner."""
        total = len(self.gates)
        if total == 0:
            return 0.0
        
        satisfied = sum(1 for g in self.gates if self._gate_satisfied(g, state))
        return 1.0 - (satisfied / total)
    
    def step(self, state):
        """Random mutation with probabilistic acceptance."""
        # Pick random variable to flip
        var = random.choice(self.vars)
        trial = dict(state)
        trial[var] = self._flip(trial[var])
        
        # Calculate energy change
        e_current = self.evaluate(state)
        e_trial = self.evaluate(trial)
        delta_e = e_trial - e_current
        
        # Accept if better, or with probability exp(-ΔE/T)
        if delta_e < 0:
            # Improvement - accept
            self.temperature *= self.cooling_rate
            return trial
        elif random.random() < math.exp(-delta_e / self.temperature):
            # Worse but accept anyway (exploration)
            self.temperature *= self.cooling_rate
            return trial
        else:
            # Reject
            self.temperature *= self.cooling_rate
            return state
    
    def _gate_satisfied(self, gate, state):
        # Same implementation as GreedyMiner
        pass
    
    def _flip(self, bit):
        # Same implementation as GreedyMiner
        pass
```

---

## Example Miner #3: Constraint Propagation

**Philosophy:** Use logical inference to propagate constraints.

```python
class PropagationMiner(CoherenceMeasure):
    """
    Constraint propagation miner.
    
    Strategy:
    - Find variables forced by constraints
    - Propagate assignments through gates
    - Fill remaining with greedy search
    """
    
    def evaluate(self, state):
        # Standard entropy calculation
        pass
    
    def step(self, state):
        """Propagate constraints once, then greedy step."""
        # Phase 1: Constraint propagation
        propagated = self._propagate(state)
        
        # Phase 2: Greedy fill undefined variables
        if None in propagated.values():
            return self._greedy_fill(propagated)
        
        return propagated
    
    def _propagate(self, state):
        """Forward/backward constraint propagation."""
        new_state = dict(state)
        changed = True
        
        while changed:
            changed = False
            
            for gate in self.gates:
                # Try forward propagation
                if self._can_forward(gate, new_state):
                    out = self._compute_output(gate, new_state)
                    if new_state[gate['out']] != out:
                        new_state[gate['out']] = out
                        changed = True
                
                # Try backward propagation
                if self._can_backward(gate, new_state):
                    inputs = self._infer_inputs(gate, new_state)
                    for var, val in inputs.items():
                        if new_state[var] != val:
                            new_state[var] = val
                            changed = True
        
        return new_state
    
    def _can_forward(self, gate, state):
        """Can we compute output from inputs?"""
        a = state.get(gate['inA'])
        if a is None:
            return False
        
        if 'inB' in gate:
            b = state.get(gate['inB'])
            if b is None:
                return False
        
        return True
    
    def _compute_output(self, gate, state):
        """Calculate gate output."""
        a = state[gate['inA']]
        
        if gate['type'] == 'NOT':
            return 1 - a
        
        b = state[gate['inB']]
        
        if gate['type'] == 'AND':
            return a & b
        elif gate['type'] == 'OR':
            return a | b
        elif gate['type'] == 'XOR':
            return a ^ b
    
    def _greedy_fill(self, state):
        """Fill undefined variables greedily."""
        # Pick first undefined variable
        for var in self.vars:
            if state[var] is None:
                # Try both values, keep better
                trial0 = dict(state)
                trial0[var] = 0
                
                trial1 = dict(state)
                trial1[var] = 1
                
                e0 = self.evaluate(trial0)
                e1 = self.evaluate(trial1)
                
                return trial0 if e0 < e1 else trial1
        
        return state
```

---

## Advanced Strategies

### Hybrid Approaches

Combine multiple strategies:

```python
class HybridMiner(CoherenceMeasure):
    """
    Multi-phase mining strategy.
    
    Phases:
    1. Constraint propagation (fast inference)
    2. Simulated annealing (exploration)
    3. Greedy refinement (exploitation)
    """
    
    def solve(self, max_iters=200, eps=1e-3):
        # Phase 1: Propagation (30% of iterations)
        propagation = PropagationMiner(self.frame)
        result1 = propagation.solve(max_iters=int(max_iters * 0.3))
        self.state = propagation.state
        
        # Phase 2: Annealing (50% of iterations)
        annealing = AnnealingMiner(self.frame)
        annealing.state = self.state
        result2 = annealing.solve(max_iters=int(max_iters * 0.5))
        self.state = annealing.state
        
        # Phase 3: Greedy (20% of iterations)
        greedy = GreedyMiner(self.frame)
        greedy.state = self.state
        result3 = greedy.solve(max_iters=int(max_iters * 0.2))
        
        return result3
```

### Population-Based

Use multiple agents:

```python
class PopulationMiner(CoherenceMeasure):
    """
    Genetic algorithm approach.
    
    Maintains population of states, evolves best ones.
    """
    
    def __init__(self, frame, population_size=10):
        super().__init__(frame)
        self.population = [self._init_state() for _ in range(population_size)]
    
    def step(self, state):
        """Evolve population one generation."""
        # Evaluate all states
        scores = [(s, self.evaluate(s)) for s in self.population]
        scores.sort(key=lambda x: x[1])
        
        # Keep top 50%
        survivors = [s for s, e in scores[:len(scores)//2]]
        
        # Create offspring via crossover + mutation
        offspring = []
        for _ in range(len(self.population) - len(survivors)):
            parent1 = random.choice(survivors)
            parent2 = random.choice(survivors)
            child = self._crossover(parent1, parent2)
            child = self._mutate(child)
            offspring.append(child)
        
        self.population = survivors + offspring
        
        # Return best state
        return scores[0][0]
```

---

## Philosophical Miners

### Designing Philosophy-Driven Strategies

**Care Ethics Approach:**
```python
class CareEthicsMiner(CoherenceMeasure):
    """
    Prioritizes maintaining existing satisfied constraints.
    
    Philosophy: Relationships matter - don't break what's working.
    """
    
    def step(self, state):
        # Calculate "care weight" for each constraint
        weights = self._calculate_care_weights(state)
        
        # Only modify variables that don't break important constraints
        return self._careful_update(state, weights)
```

**Pragmatic Approach:**
```python
class PragmaticMiner(CoherenceMeasure):
    """
    Focuses on practical improvements, ignores theory.
    
    Philosophy: What works is what matters.
    """
    
    def step(self, state):
        # Try random changes, keep if they work
        if random.random() < 0.5:
            return self._random_perturbation(state)
        else:
            return self._greedy_step(state)
```

**Holistic Approach:**
```python
class HolisticMiner(CoherenceMeasure):
    """
    Considers system as interconnected whole.
    
    Philosophy: Parts are defined by their relations.
    """
    
    def step(self, state):
        # Update variables based on their connectivity
        connectivity = self._calculate_connectivity()
        return self._update_by_influence(state, connectivity)
```

---

## Testing Your Miner

### Unit Tests

```python
import unittest

class TestMyMiner(unittest.TestCase):
    def setUp(self):
        self.frame = {
            'id': 'test',
            'vars': ['v0', 'v1', 'v2'],
            'gates': [
                {'type': 'AND', 'inA': 'v0', 'inB': 'v1', 'out': 'v2'}
            ]
        }
    
    def test_entropy_calculation(self):
        miner = MyMiner(self.frame)
        
        # Perfect state
        state = {'v0': 1, 'v1': 1, 'v2': 1}
        self.assertEqual(miner.evaluate(state), 0.0)
        
        # Wrong state
        state = {'v0': 1, 'v1': 1, 'v2': 0}
        self.assertGreater(miner.evaluate(state), 0.0)
    
    def test_solving(self):
        miner = MyMiner(self.frame)
        result = miner.solve(max_iters=100)
        
        # Should reduce entropy
        self.assertGreater(result['deltaE'], 0)
        
        # Should converge
        self.assertLess(result['state1_entropy'], 0.5)
    
    def test_trajectory(self):
        miner = MyMiner(self.frame)
        result = miner.solve()
        
        # Trajectory should show monotonic decrease
        entropies = [step['entropy'] for step in result['trajectory']]
        for i in range(1, len(entropies)):
            self.assertLessEqual(entropies[i], entropies[i-1])
```

### Benchmark Against Reference

```python
def benchmark_miner(MinerClass, num_frames=10):
    """Compare your miner to greedy baseline."""
    
    baseline_scores = []
    miner_scores = []
    
    for i in range(num_frames):
        frame = generate_random_frame(n_vars=20, constraints_per_var=3)
        
        # Test baseline
        baseline = GreedyMiner(frame)
        result_baseline = baseline.solve()
        baseline_scores.append(result_baseline['deltaE'])
        
        # Test your miner
        miner = MinerClass(frame)
        result_miner = miner.solve()
        miner_scores.append(result_miner['deltaE'])
    
    print(f"Baseline avg ΔE: {sum(baseline_scores) / len(baseline_scores):.3f}")
    print(f"Your miner avg ΔE: {sum(miner_scores) / len(miner_scores):.3f}")
    
    improvement = (sum(miner_scores) - sum(baseline_scores)) / sum(baseline_scores) * 100
    print(f"Improvement: {improvement:+.1f}%")
```

---

## Performance Optimization

### Caching

```python
class OptimizedMiner(CoherenceMeasure):
    def __init__(self, frame):
        super().__init__(frame)
        self._entropy_cache = {}
    
    def evaluate(self, state):
        # Convert state to hashable key
        key = tuple(sorted(state.items()))
        
        if key not in self._entropy_cache:
            self._entropy_cache[key] = self._compute_entropy(state)
        
        return self._entropy_cache[key]
```

### Incremental Updates

```python
def step(self, state):
    """Only recalculate affected constraints."""
    var_to_flip = self._choose_variable(state)
    affected_gates = self._get_affected_gates(var_to_flip)
    
    # Only evaluate affected gates
    delta = self._incremental_entropy_change(state, var_to_flip, affected_gates)
    
    if delta < 0:
        new_state = dict(state)
        new_state[var_to_flip] = 1 - new_state[var_to_flip]
        return new_state
    
    return state
```

---

## Deployment

### Integration with INAI System

```python
from inai import MinerRunner

class MyCustomMiner(CoherenceMeasure):
    # Your implementation
    pass

# Register with INAI
runner = MinerRunner(
    miner_class=MyCustomMiner,
    miner_wallet='0x...',
    operator_wallet='0x...',
    private_key='0x...'
)

# Start mining
runner.run()
```

### Configuration

```python
config = {
    'miner_type': 'MyCustomMiner',
    'max_iters': 200,
    'submission_interval': 900,  # seconds
    'ipfs_endpoint': 'https://api.pinata.cloud',
    'rpc_url': 'https://mainnet.base.org'
}
```

---

## Best Practices

**Do:**
- Record complete trajectories (verifiability)
- Handle edge cases (None values, empty gates)
- Test on diverse frame sizes
- Document your philosophy
- Optimize for both speed and quality

**Don't:**
- Hardcode frame-specific solutions
- Ignore constraint types (NOT, AND, OR, XOR)
- Submit proofs with ΔE ≤ 0
- Forget to handle gas optimization
- Skip trajectory validation

---

## Resources

- **Core Logic:** `core/logic.py`
- **Reference Solver:** `core/solver.py`
- **Verification:** `core/verify.py`
- **Contract ABIs:** `artifacts/`

---

## Community

Share your miner designs:
- GitHub Discussions
- Discord #miner-dev channel
- Research papers

---

**Happy mining! May your strategies achieve coherence.** ⬡
