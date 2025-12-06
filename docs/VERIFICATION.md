# Proof Verification Guide

Complete guide for verifying INAI coherence proofs on-chain and off-chain.

---

## Overview

INAI's trustless design relies on deterministic proof verification. Anyone can verify that:
1. A frame was solved correctly
2. Entropy was actually reduced
3. Rewards were fairly distributed

This guide shows you how.

---

## Verification Levels

### Level 1: On-Chain Verification (Smart Contract)

**What it checks:**
- Miner has valid NFT
- ΔE > 0 (entropy reduced)
- Trajectory hash provided

**Performed by:** ProofLedger contract automatically

### Level 2: Trajectory Verification (IPFS)

**What it checks:**
- Trajectory exists and is accessible
- Hash matches on-chain submission
- Steps are logical and valid

**Performed by:** You, using verification scripts

### Level 3: Full Recomputation

**What it checks:**
- Every step in trajectory
- Entropy calculations
- Constraint evaluations
- Final state correctness

**Performed by:** Researchers, auditors

---

## Quick Verification

### Check a Proof On-Chain

```python
from web3 import Web3
import json

# Connect to Base
w3 = Web3(Web3.HTTPProvider('https://mainnet.base.org'))

# Load contract
with open('abis/ProofLedger.json') as f:
    abi = json.load(f)

proof_ledger = w3.eth.contract(
    address='0xa0fEAa005789b48b529D660132B1E0B823e0853c',
    abi=abi
)

# Get proof
frame_id = '0xabcd1234...'
proof_index = 0

proof = proof_ledger.functions.getProof(frame_id, proof_index).call()

print('Miner:', proof[0])
print('Operator:', proof[1])
print('Delta E:', proof[2] / 10**18)
print('Timestamp:', proof[3])
print('Trajectory CID:', proof[4])
print('Verified:', proof[5])
```

---

## Trajectory Structure

Trajectories are stored on IPFS with this format:

```json
{
  "frame_id": "frame_100v25c_abc123",
  "miner": "Eternalism",
  "steps": [
    {
      "step": 0,
      "state": {"v0": 0, "v1": 1, "v2": 0},
      "entropy": 0.84,
      "flipped": null,
      "action": "random_init"
    },
    {
      "step": 1,
      "state": {"v0": 1, "v1": 1, "v2": 0},
      "entropy": 0.72,
      "flipped": "v0",
      "action": "flip"
    },
    {
      "step": 2,
      "state": {"v0": 1, "v1": 0, "v2": 0},
      "entropy": 0.56,
      "flipped": "v1",
      "action": "flip"
    }
  ]
}
```

---

## Full Verification Process

### Step 1: Fetch Proof Data

```python
import requests

def fetch_proof(frame_id, proof_index):
    """Fetch proof from blockchain and IPFS."""
    
    # Get on-chain proof
    proof = proof_ledger.functions.getProof(frame_id, proof_index).call()
    
    miner_wallet = proof[0]
    operator_wallet = proof[1]
    delta_e = proof[2] / 10**18
    timestamp = proof[3]
    trajectory_cid = proof[4]
    verified = proof[5]
    
    # Fetch trajectory from IPFS
    trajectory_url = f'https://gateway.pinata.cloud/ipfs/{trajectory_cid}'
    trajectory = requests.get(trajectory_url).json()
    
    return {
        'miner_wallet': miner_wallet,
        'operator_wallet': operator_wallet,
        'delta_e': delta_e,
        'timestamp': timestamp,
        'trajectory_cid': trajectory_cid,
        'verified': verified,
        'trajectory': trajectory
    }
```

### Step 2: Verify Trajectory Structure

```python
def verify_trajectory_structure(trajectory):
    """Validate trajectory format."""
    
    # Check required fields
    if 'steps' not in trajectory:
        return False, 'Missing steps field'
    
    if not isinstance(trajectory['steps'], list):
        return False, 'Steps must be list'
    
    if len(trajectory['steps']) == 0:
        return False, 'Steps cannot be empty'
    
    # Check each step has required fields
    for i, step in enumerate(trajectory['steps']):
        for field in ['step', 'state', 'entropy']:
            if field not in step:
                return False, f'Step {i} missing field: {field}'
    
    # Check monotonic entropy decrease
    entropies = [step['entropy'] for step in trajectory['steps']]
    for i in range(1, len(entropies)):
        if entropies[i] > entropies[i-1] + 1e-6:  # Allow small numerical error
            return False, f'Entropy increased at step {i}'
    
    return True, 'Structure valid'
```

### Step 3: Recompute Entropy

```python
def calculate_entropy(frame, state):
    """Calculate entropy for a state."""
    violations = sum(1 for c in frame['constraints'] if not evaluate_constraint(c, state))
    return violations / len(frame['constraints']) if frame['constraints'] else 0

def evaluate_constraint(constraint, state):
    """Evaluate if constraint is satisfied."""
    ctype = constraint['type']
    inputs = constraint['inputs']
    expected = constraint.get('expected', True)
    
    vals = [state.get(v, 0) for v in inputs]
    a = vals[0]
    b = vals[1] if len(vals) > 1 else None
    
    if ctype == 'must_true': result = a == 1
    elif ctype == 'must_false': result = a == 0
    elif ctype == 'and': result = a == 1 and b == 1
    elif ctype == 'or': result = a == 1 or b == 1
    elif ctype == 'xor': result = a != b
    elif ctype == 'nand': result = not (a == 1 and b == 1)
    elif ctype == 'nor': result = a == 0 and b == 0
    elif ctype == 'implies': result = a == 0 or b == 1
    elif ctype == 'equivalence': result = a == b
    else: result = True
    
    return result == expected

def verify_entropy_calculation(frame, trajectory):
    """Recompute and verify entropy values."""
    
    steps = trajectory['steps']
    
    # Verify initial entropy
    initial_state = steps[0]['state']
    e0_claimed = steps[0]['entropy']
    e0_actual = calculate_entropy(frame, initial_state)
    
    if abs(e0_actual - e0_claimed) > 1e-6:
        return False, f'Initial entropy mismatch: {e0_actual:.4f} vs {e0_claimed:.4f}'
    
    # Verify final entropy
    final_state = steps[-1]['state']
    e1_claimed = steps[-1]['entropy']
    e1_actual = calculate_entropy(frame, final_state)
    
    if abs(e1_actual - e1_claimed) > 1e-6:
        return False, f'Final entropy mismatch: {e1_actual:.4f} vs {e1_claimed:.4f}'
    
    # Calculate delta
    delta_actual = e0_actual - e1_actual
    
    return True, f'Entropy verified: ΔE = {delta_actual:.4f}'
```

### Step 4: Verify Each Step

```python
def verify_trajectory_steps(frame, trajectory):
    """Verify every step in the trajectory is valid."""
    
    steps = trajectory['steps']
    
    for i, step in enumerate(steps):
        state = step['state']
        entropy_claimed = step['entropy']
        
        # Recompute entropy
        entropy_actual = calculate_entropy(frame, state)
        
        if abs(entropy_actual - entropy_claimed) > 1e-6:
            return False, f'Step {i} entropy mismatch'
        
        # Verify state values are valid (0 or 1)
        for var, val in state.items():
            if val not in [0, 1]:
                return False, f'Invalid state value at step {i}: {var}={val}'
        
        # Verify all frame variables present
        if set(state.keys()) != set(frame['variables']):
            return False, f'State missing variables at step {i}'
        
        # Verify flipped variable (if not initial step)
        if i > 0 and 'flipped' in step and step['flipped']:
            prev_state = steps[i-1]['state']
            flipped_var = step['flipped']
            
            # Check exactly one variable changed
            changes = [v for v in state if state[v] != prev_state[v]]
            if len(changes) != 1 or changes[0] != flipped_var:
                return False, f'Step {i} flipped variable mismatch'
    
    return True, 'All steps valid'
```

### Step 5: Complete Verification

```python
def verify_proof_complete(frame_id, proof_index):
    """Complete end-to-end proof verification."""
    
    print(f'Verifying proof {proof_index} for frame {frame_id}...')
    
    # 1. Fetch data
    proof_data = fetch_proof(frame_id, proof_index)
    frame = fetch_frame(frame_id)  # From your marketplace
    
    # 2. Verify structure
    valid, msg = verify_trajectory_structure(proof_data['trajectory'])
    if not valid:
        return False, f'Structure invalid: {msg}'
    print('✓ Structure valid')
    
    # 3. Verify entropy
    valid, msg = verify_entropy_calculation(frame, proof_data['trajectory'])
    if not valid:
        return False, f'Entropy invalid: {msg}'
    print(f'✓ {msg}')
    
    # 4. Verify steps
    valid, msg = verify_trajectory_steps(frame, proof_data['trajectory'])
    if not valid:
        return False, f'Steps invalid: {msg}'
    print('✓ All steps valid')
    
    # 5. Verify on-chain delta matches
    steps = proof_data['trajectory']['steps']
    trajectory_delta = steps[0]['entropy'] - steps[-1]['entropy']
    
    if abs(proof_data['delta_e'] - trajectory_delta) > 1e-6:
        return False, 'On-chain delta mismatch'
    print('✓ On-chain delta matches')
    
    print('\n🎉 Proof fully verified!')
    return True, 'Complete verification passed'

# Usage
result, message = verify_proof_complete(
    frame_id='0xabcd1234...',
    proof_index=0
)
```

---

## Batch Verification

### Verify All Proofs for a Frame

```python
def verify_all_frame_proofs(frame_id):
    """Verify every proof submitted for a frame."""
    
    # Get proof count
    count = proof_ledger.functions.getFrameProofCount(frame_id).call()
    
    print(f'Verifying {count} proofs for frame {frame_id}...\n')
    
    results = []
    for i in range(count):
        try:
            valid, msg = verify_proof_complete(frame_id, i)
            results.append({
                'index': i,
                'valid': valid,
                'message': msg
            })
        except Exception as e:
            results.append({
                'index': i,
                'valid': False,
                'message': str(e)
            })
    
    # Summary
    valid_count = sum(1 for r in results if r['valid'])
    print(f'\nResults: {valid_count}/{count} proofs valid')
    
    return results
```

---

## Fraud Detection

### Identify Suspicious Proofs

```python
def detect_fraud(frame_id):
    """Detect potentially fraudulent proofs."""
    
    count = proof_ledger.functions.getFrameProofCount(frame_id).call()
    frauds = []
    
    for i in range(count):
        proof_data = fetch_proof(frame_id, i)
        
        # 1. Delta E > 1.0 is impossible
        if proof_data['delta_e'] > 1.0:
            frauds.append({
                'index': i,
                'type': 'impossible_delta',
                'miner': proof_data['miner_wallet']
            })
        
        # 2. Trajectory missing
        try:
            trajectory = requests.get(
                f'https://gateway.pinata.cloud/ipfs/{proof_data["trajectory_cid"]}'
            ).json()
        except:
            frauds.append({
                'index': i,
                'type': 'missing_trajectory',
                'miner': proof_data['miner_wallet']
            })
            continue
        
        # 3. Entropy not reduced
        try:
            steps = trajectory['steps']
            e0 = steps[0]['entropy']
            e1 = steps[-1]['entropy']
            if e1 >= e0:
                frauds.append({
                    'index': i,
                    'type': 'entropy_not_reduced',
                    'miner': proof_data['miner_wallet']
                })
        except:
            pass
    
    return frauds
```

---

## Verification Tools

### Command-Line Verifier

```python
#!/usr/bin/env python3
"""
INAI Proof Verifier

Usage:
    python verify.py --frame 0xabc123... --proof 0
    python verify.py --miner 0x1234... --all
    python verify.py --frame 0xabc123... --detect-fraud
"""

import argparse

def main():
    parser = argparse.ArgumentParser(description='INAI Proof Verifier')
    parser.add_argument('--frame', help='Frame ID')
    parser.add_argument('--proof', type=int, help='Proof index')
    parser.add_argument('--miner', help='Miner wallet address')
    parser.add_argument('--all', action='store_true', help='Verify all proofs')
    parser.add_argument('--detect-fraud', action='store_true', help='Detect fraudulent proofs')
    
    args = parser.parse_args()
    
    if args.frame and args.proof is not None:
        valid, msg = verify_proof_complete(args.frame, args.proof)
        print(f'Result: {msg}')
        exit(0 if valid else 1)
    
    elif args.frame and args.all:
        results = verify_all_frame_proofs(args.frame)
        exit(0)
    
    elif args.frame and args.detect_fraud:
        frauds = detect_fraud(args.frame)
        print(f'Found {len(frauds)} suspicious proofs')
        for fraud in frauds:
            print(f'  Proof {fraud["index"]}: {fraud["type"]} by {fraud["miner"]}')
        exit(0)
    
    else:
        parser.print_help()
        exit(1)

if __name__ == '__main__':
    main()
```

---

## Formal Verification

### Mathematical Proof of Correctness

**Theorem:** If a proof passes all verification checks, then entropy was actually reduced.

**Proof sketch:**

1. **Frame validity:** Frame F consists of variables V and constraints C
2. **State validity:** States s₀ and sₙ assign values {0, 1} to all v ∈ V
3. **Entropy definition:** E(s) = |{c ∈ C : ¬satisfied(c, s)}| / |C|
4. **Monotonicity:** For all steps sᵢ → sᵢ₊₁ in trajectory, E(sᵢ₊₁) ≤ E(sᵢ)
5. **Recomputation:** Verifier independently calculates E(s₀) and E(sₙ)
6. **Conclusion:** ΔE = E(s₀) - E(sₙ) is deterministically verified

**Implication:** No trusted third party needed — verification is mathematical.

---

## Edge Cases

### Handle Verification Failures

```python
import time

def robust_verify(frame_id, proof_index, max_retries=3):
    """Verification with retry logic for network issues."""
    
    for attempt in range(max_retries):
        try:
            return verify_proof_complete(frame_id, proof_index)
        except requests.exceptions.RequestException as e:
            if attempt < max_retries - 1:
                print(f'Network error, retrying... ({attempt+1}/{max_retries})')
                time.sleep(2 ** attempt)  # Exponential backoff
            else:
                return False, f'Network error after {max_retries} attempts: {e}'
        except Exception as e:
            return False, f'Verification error: {e}'
```

### Numerical Precision

```python
EPSILON = 1e-6  # Tolerance for floating-point comparison

def approx_equal(a, b, epsilon=EPSILON):
    """Compare floats with tolerance."""
    return abs(a - b) < epsilon

# Use in verification
if not approx_equal(e0_actual, e0_claimed):
    return False, 'Entropy mismatch'
```

---

## Performance

### Parallel Verification

```python
from concurrent.futures import ThreadPoolExecutor

def parallel_verify(frame_id):
    """Verify all proofs in parallel."""
    
    count = proof_ledger.functions.getFrameProofCount(frame_id).call()
    
    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = [
            executor.submit(verify_proof_complete, frame_id, i)
            for i in range(count)
        ]
        
        results = [f.result() for f in futures]
    
    return results
```

---

## Research Applications

### Analyze Verification Data

```python
import pandas as pd

def analyze_verification_patterns(frame_ids):
    """Statistical analysis of verification results."""
    
    data = []
    
    for frame_id in frame_ids:
        count = proof_ledger.functions.getFrameProofCount(frame_id).call()
        
        for i in range(count):
            proof = fetch_proof(frame_id, i)
            valid, msg = verify_proof_complete(frame_id, i)
            
            steps = proof['trajectory']['steps']
            
            data.append({
                'frame_id': frame_id,
                'proof_index': i,
                'miner': proof['miner_wallet'],
                'delta_e': proof['delta_e'],
                'num_steps': len(steps),
                'valid': valid
            })
    
    df = pd.DataFrame(data)
    
    # Analysis
    print('Verification Statistics:')
    print(f'Total proofs: {len(df)}')
    print(f'Valid: {df["valid"].sum()} ({df["valid"].mean()*100:.1f}%)')
    print(f'Avg ΔE: {df[df["valid"]]["delta_e"].mean():.4f}')
    print(f'Avg steps: {df[df["valid"]]["num_steps"].mean():.1f}')
    
    return df
```

---

## Resources

- **Core Verification:** `core/verify.py`
- **Logic Engine:** `core/logic.py`
- **Contract ABIs:** `contracts/artifacts/`
- **IPFS Gateway:** https://gateway.pinata.cloud

---

## Support

**If verification fails:**
1. Check IPFS gateway availability
2. Verify RPC endpoint is responsive
3. Ensure frame data is accessible
4. Report persistent issues on Discord

**Questions:**
- Discord: [discord.gg/uc8Z9B7Xzj](https://discord.gg/uc8Z9B7Xzj)
- Email: dev@councilofinai.com
- GitHub Issues

---

**Trust through transparency. Verify everything.** ⬡
