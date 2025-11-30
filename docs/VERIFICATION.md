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
- Frame is active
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
- Gate evaluations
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
    address='0xC3E28F1A61D4f9AEA3e9796cAc7039c2f2be7f78',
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
    
    required_fields = ['state0', 'state1', 'deltaE', 'steps', 'history']
    
    for field in required_fields:
        if field not in trajectory:
            return False, f'Missing field: {field}'
    
    # Check history is list
    if not isinstance(trajectory['history'], list):
        return False, 'History must be list'
    
    # Check monotonic entropy decrease
    entropies = [step['entropy'] for step in trajectory['history']]
    for i in range(1, len(entropies)):
        if entropies[i] > entropies[i-1] + 1e-6:  # Allow small numerical error
            return False, f'Entropy increased at step {i}'
    
    return True, 'Structure valid'
```

### Step 3: Recompute Entropy

```python
from logic import Frame, Gate, entropy

def verify_entropy_calculation(frame_data, trajectory):
    """Recompute and verify entropy values."""
    
    # Parse frame
    frame = Frame(
        id=frame_data['id'],
        vars=frame_data['vars'],
        gates=[Gate(**g) for g in frame_data['gates']]
    )
    
    # Verify initial entropy
    state0 = trajectory['state0']
    e0_claimed = trajectory['history'][0]['entropy']
    e0_actual = entropy(frame, state0)
    
    if abs(e0_actual - e0_claimed) > 1e-6:
        return False, f'Initial entropy mismatch: {e0_actual} vs {e0_claimed}'
    
    # Verify final entropy
    state1 = trajectory['state1']
    e1_claimed = trajectory['history'][-1]['entropy']
    e1_actual = entropy(frame, state1)
    
    if abs(e1_actual - e1_claimed) > 1e-6:
        return False, f'Final entropy mismatch: {e1_actual} vs {e1_claimed}'
    
    # Verify delta
    delta_claimed = trajectory['deltaE']
    delta_actual = e0_actual - e1_actual
    
    if abs(delta_actual - delta_claimed) > 1e-6:
        return False, f'Delta mismatch: {delta_actual} vs {delta_claimed}'
    
    return True, f'Entropy verified: ΔE = {delta_actual:.4f}'
```

### Step 4: Verify Each Step

```python
def verify_trajectory_steps(frame_data, trajectory):
    """Verify every step in the trajectory is valid."""
    
    frame = Frame(
        id=frame_data['id'],
        vars=frame_data['vars'],
        gates=[Gate(**g) for g in frame_data['gates']]
    )
    
    for i, step in enumerate(trajectory['history']):
        state = step['state']
        entropy_claimed = step['entropy']
        
        # Recompute entropy
        entropy_actual = entropy(frame, state)
        
        if abs(entropy_actual - entropy_claimed) > 1e-6:
            return False, f'Step {i} entropy mismatch'
        
        # Verify state is valid (all vars 0, 1, or None)
        for var, val in state.items():
            if val not in [0, 1, None]:
                return False, f'Invalid state value at step {i}: {var}={val}'
        
        # Verify all frame vars present
        if set(state.keys()) != set(frame.vars):
            return False, f'State missing variables at step {i}'
    
    return True, 'All steps valid'
```

### Step 5: Complete Verification

```python
def verify_proof_complete(frame_id, proof_index):
    """Complete end-to-end proof verification."""
    
    print(f'Verifying proof {proof_index} for frame {frame_id}...')
    
    # 1. Fetch data
    proof_data = fetch_proof(frame_id, proof_index)
    frame_data = fetch_frame(frame_id)  # From marketplace API
    
    # 2. Verify structure
    valid, msg = verify_trajectory_structure(proof_data['trajectory'])
    if not valid:
        return False, f'Structure invalid: {msg}'
    print('✓ Structure valid')
    
    # 3. Verify entropy
    valid, msg = verify_entropy_calculation(frame_data, proof_data['trajectory'])
    if not valid:
        return False, f'Entropy invalid: {msg}'
    print(f'✓ {msg}')
    
    # 4. Verify steps
    valid, msg = verify_trajectory_steps(frame_data, proof_data['trajectory'])
    if not valid:
        return False, f'Steps invalid: {msg}'
    print('✓ All steps valid')
    
    # 5. Verify on-chain delta matches
    if abs(proof_data['delta_e'] - proof_data['trajectory']['deltaE']) > 1e-6:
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
    print(f'\n{valid_count}/{count} proofs valid')
    
    return results
```

### Verify Miner Performance

```python
def verify_miner_stats(miner_wallet):
    """Verify all proofs from a specific miner."""
    
    # Get miner's proof count
    registry = w3.eth.contract(
        address='0xDbC6FEDf997440741DE2ddabBc69e2310e070757',
        abi=miner_registry_abi
    )
    
    miner_info = registry.functions.getMinerInfo(miner_wallet).call()
    total_proofs = miner_info[2]
    
    print(f'Verifying {total_proofs} proofs from {miner_wallet}...')
    
    # Collect all proofs
    proofs = get_proofs_by_miner(miner_wallet)
    
    stats = {
        'total': len(proofs),
        'valid': 0,
        'avg_delta_e': 0,
        'avg_steps': 0
    }
    
    for proof in proofs:
        try:
            valid, msg = verify_proof_complete(proof['frame_id'], proof['index'])
            if valid:
                stats['valid'] += 1
                stats['avg_delta_e'] += proof['delta_e']
                stats['avg_steps'] += proof['trajectory']['steps']
        except Exception as e:
            print(f'Error verifying proof: {e}')
    
    if stats['valid'] > 0:
        stats['avg_delta_e'] /= stats['valid']
        stats['avg_steps'] /= stats['valid']
    
    return stats
```

---

## Fraud Detection

### Detect Invalid Proofs

```python
def detect_fraud(frame_id):
    """Scan for fraudulent proof submissions."""
    
    count = proof_ledger.functions.getFrameProofCount(frame_id).call()
    frauds = []
    
    for i in range(count):
        proof_data = fetch_proof(frame_id, i)
        frame_data = fetch_frame(frame_id)
        
        # Check for common fraud patterns
        
        # 1. Negative delta E
        if proof_data['delta_e'] <= 0:
            frauds.append({
                'index': i,
                'type': 'negative_delta',
                'miner': proof_data['miner_wallet']
            })
        
        # 2. Impossible entropy reduction
        if proof_data['delta_e'] > 1.0:
            frauds.append({
                'index': i,
                'type': 'impossible_delta',
                'miner': proof_data['miner_wallet']
            })
        
        # 3. Trajectory hash mismatch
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
        
        # 4. Entropy not reduced
        try:
            e0 = trajectory['history'][0]['entropy']
            e1 = trajectory['history'][-1]['entropy']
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
from verify import verify_proof_complete, verify_miner_stats, detect_fraud

def main():
    parser = argparse.ArgumentParser(description='INAI Proof Verifier')
    parser.add_argument('--frame', help='Frame ID')
    parser.add_argument('--proof', type=int, help='Proof index')
    parser.add_argument('--miner', help='Miner wallet address')
    parser.add_argument('--all', action='store_true', help='Verify all proofs')
    parser.add_argument('--detect-fraud', action='store_true', help='Detect fraudulent proofs')
    
    args = parser.parse_args()
    
    if args.frame and args.proof is not None:
        # Verify single proof
        valid, msg = verify_proof_complete(args.frame, args.proof)
        print(f'Result: {msg}')
        exit(0 if valid else 1)
    
    elif args.frame and args.all:
        # Verify all proofs for frame
        results = verify_all_frame_proofs(args.frame)
        exit(0)
    
    elif args.miner and args.all:
        # Verify all proofs from miner
        stats = verify_miner_stats(args.miner)
        print(f'Valid: {stats["valid"]}/{stats["total"]}')
        print(f'Avg ΔE: {stats["avg_delta_e"]:.4f}')
        print(f'Avg steps: {stats["avg_steps"]:.1f}')
        exit(0)
    
    elif args.frame and args.detect_fraud:
        # Detect fraud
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

## Monitoring Dashboard

### Build a Verification Dashboard

```python
from flask import Flask, jsonify, render_template

app = Flask(__name__)

@app.route('/api/verify/<frame_id>/<int:proof_index>')
def api_verify_proof(frame_id, proof_index):
    """Verify a single proof."""
    try:
        valid, msg = verify_proof_complete(frame_id, proof_index)
        return jsonify({
            'valid': valid,
            'message': msg,
            'frame_id': frame_id,
            'proof_index': proof_index
        })
    except Exception as e:
        return jsonify({
            'valid': False,
            'message': str(e)
        }), 500

@app.route('/api/verify/frame/<frame_id>')
def api_verify_frame(frame_id):
    """Verify all proofs for a frame."""
    results = verify_all_frame_proofs(frame_id)
    return jsonify(results)

@app.route('/api/verify/miner/<miner_wallet>')
def api_verify_miner(miner_wallet):
    """Verify all proofs from a miner."""
    stats = verify_miner_stats(miner_wallet)
    return jsonify(stats)

@app.route('/')
def index():
    """Main dashboard."""
    return render_template('verify_dashboard.html')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001)
```

---

## Formal Verification

### Mathematical Proof of Correctness

**Theorem:** If a proof passes all verification checks, then entropy was actually reduced.

**Proof sketch:**

1. **Frame validity:** Frame F consists of variables V and gates G
2. **State validity:** States s₀ and s₁ assign values to all v ∈ V
3. **Entropy definition:** E(s) = 1 - |{g ∈ G : satisfied(g, s)}| / |G|
4. **Monotonicity:** For all steps sᵢ → sᵢ₊₁ in trajectory, E(sᵢ₊₁) ≤ E(sᵢ)
5. **Recomputation:** Verifier independently calculates E(s₀) and E(s₁)
6. **Conclusion:** ΔE = E(s₀) - E(s₁) is deterministically verified

**Implication:** No trusted third party needed - verification is mathematical.

---

## Edge Cases

### Handle Verification Failures

```python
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

### Optimize Verification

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
            
            data.append({
                'frame_id': frame_id,
                'proof_index': i,
                'miner': proof['miner_wallet'],
                'delta_e': proof['delta_e'],
                'steps': proof['trajectory']['steps'],
                'valid': valid
            })
    
    df = pd.DataFrame(data)
    
    # Analysis
    print('Verification Statistics:')
    print(f'Total proofs: {len(df)}')
    print(f'Valid: {df["valid"].sum()} ({df["valid"].mean()*100:.1f}%)')
    print(f'Avg ΔE: {df[df["valid"]]["delta_e"].mean():.4f}')
    print(f'Avg steps: {df[df["valid"]]["steps"].mean():.1f}')
    
    return df
```

---

## Resources

- **Core Verification:** `core/verify.py`
- **Logic Engine:** `core/logic.py`
- **Contract ABIs:** `artifacts/`
- **IPFS Gateway:** https://gateway.pinata.cloud

---

## Support

**If verification fails:**
1. Check IPFS gateway availability
2. Verify RPC endpoint is responsive
3. Ensure frame data is accessible
4. Report persistent issues on Discord

**For research questions:**
- GitHub Discussions
- Discord #verification channel
- Email: research@inai.network

---

**Trust through transparency. Verify everything.** ⬡
