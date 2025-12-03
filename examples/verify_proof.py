#!/usr/bin/env python3
"""
INAI Proof Verification Example

Demonstrates how to verify an INAI coherence proof end-to-end:
1. Fetch proof from blockchain
2. Retrieve trajectory from IPFS
3. Verify entropy calculations
4. Validate trajectory steps

Requirements:
    pip install web3 requests

Usage:
    python verify_proof.py <frame_id> <proof_index>
    python verify_proof.py 0xabcd1234... 0
    python verify_proof.py --help
"""

import sys
import json
import argparse
import requests
from pathlib import Path
from web3 import Web3

# Contract addresses
PROOF_LEDGER_ADDRESS = '0xC3E28F1A61D4f9AEA3e9796cAc7039c2f2be7f78'
BASE_RPC = 'https://mainnet.base.org'
IPFS_GATEWAY = 'https://gateway.pinata.cloud'

# Tolerance for floating point comparison
EPSILON = 1e-6


def load_proof_ledger_abi():
    """Load ProofLedger ABI."""
    artifact_path = (Path(__file__).parent.parent / 'contracts' / 'artifacts' / 
                    'contracts' / 'ProofLedger.sol' / 'ProofLedger.json')
    
    with open(artifact_path) as f:
        return json.load(f)['abi']


def evaluate_constraint(constraint, state):
    """Evaluate if a constraint is satisfied."""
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


def calculate_entropy(frame, state):
    """Calculate entropy for a state."""
    if not frame['constraints']:
        return 0
    violations = sum(1 for c in frame['constraints'] if not evaluate_constraint(c, state))
    return violations / len(frame['constraints'])


def fetch_proof_from_chain(w3, frame_id, proof_index):
    """Fetch proof data from blockchain."""
    print(f"📡 Fetching proof from blockchain...")
    
    abi = load_proof_ledger_abi()
    ledger = w3.eth.contract(address=PROOF_LEDGER_ADDRESS, abi=abi)
    
    try:
        proof = ledger.functions.getProof(frame_id, proof_index).call()
        
        return {
            'minerWallet': proof[0],
            'operatorWallet': proof[1],
            'deltaE': proof[2] / 10**18,  # Convert from scaled integer
            'timestamp': proof[3],
            'trajectoryCID': proof[4],
            'verified': proof[5]
        }
    except Exception as e:
        print(f"❌ Failed to fetch proof: {e}")
        return None


def fetch_trajectory_from_ipfs(cid):
    """Fetch trajectory from IPFS."""
    print(f"📦 Fetching trajectory from IPFS...")
    print(f"   CID: {cid}")
    
    url = f"{IPFS_GATEWAY}/ipfs/{cid}"
    
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"❌ Failed to fetch from IPFS: {e}")
        return None


def fetch_frame_data(frame_id):
    """
    Fetch frame data from marketplace API.
    In production, this would query the actual API.
    For this example, we show the structure.
    """
    print(f"🎯 Fetching frame data...")
    
    # In production:
    # url = f"https://www.councilofinai.com/api/frames/{frame_id}"
    # response = requests.get(url)
    # return response.json()
    
    # For example, return a sample frame structure
    print("   ⚠️  Using example frame (replace with actual API call)")
    return {
        'id': frame_id,
        'variables': ['v0', 'v1', 'v2'],
        'constraints': [
            {'id': 'c0', 'type': 'and', 'inputs': ['v0', 'v1'], 'expected': True},
            {'id': 'c1', 'type': 'or', 'inputs': ['v1', 'v2'], 'expected': True}
        ]
    }


def verify_trajectory_structure(trajectory):
    """Verify trajectory has required fields."""
    print(f"\n{'='*60}")
    print("STEP 1: Verify Trajectory Structure")
    print(f"{'='*60}")
    
    # Check for steps array
    if 'steps' not in trajectory:
        print(f"❌ Missing field: steps")
        return False
    print(f"✅ Has field: steps")
    
    # Check steps is a list
    if not isinstance(trajectory['steps'], list):
        print(f"❌ Steps must be a list")
        return False
    
    if len(trajectory['steps']) == 0:
        print(f"❌ Steps cannot be empty")
        return False
    
    print(f"✅ Steps has {len(trajectory['steps'])} entries")
    
    # Check each step has required fields
    for i, step in enumerate(trajectory['steps']):
        for field in ['step', 'state', 'entropy']:
            if field not in step:
                print(f"❌ Step {i} missing field: {field}")
                return False
    print(f"✅ All steps have required fields")
    
    # Check monotonic entropy decrease (with tolerance)
    print(f"\n📉 Checking entropy monotonicity...")
    entropies = [step['entropy'] for step in trajectory['steps']]
    
    for i in range(1, len(entropies)):
        if entropies[i] > entropies[i-1] + EPSILON:
            print(f"❌ Entropy increased at step {i}: {entropies[i-1]:.6f} -> {entropies[i]:.6f}")
            return False
    
    print(f"✅ Entropy decreased monotonically")
    
    return True


def verify_entropy_calculations(frame_data, trajectory):
    """Recompute and verify entropy values."""
    print(f"\n{'='*60}")
    print("STEP 2: Verify Entropy Calculations")
    print(f"{'='*60}")
    
    steps = trajectory['steps']
    
    # Verify initial entropy
    state0 = steps[0]['state']
    e0_claimed = steps[0]['entropy']
    e0_actual = calculate_entropy(frame_data, state0)
    
    print(f"\n🔢 Initial Entropy:")
    print(f"   Claimed: {e0_claimed:.6f}")
    print(f"   Actual:  {e0_actual:.6f}")
    print(f"   Diff:    {abs(e0_actual - e0_claimed):.9f}")
    
    if abs(e0_actual - e0_claimed) > EPSILON:
        print(f"❌ Initial entropy mismatch!")
        return False
    print(f"✅ Initial entropy verified")
    
    # Verify final entropy
    state1 = steps[-1]['state']
    e1_claimed = steps[-1]['entropy']
    e1_actual = calculate_entropy(frame_data, state1)
    
    print(f"\n🔢 Final Entropy:")
    print(f"   Claimed: {e1_claimed:.6f}")
    print(f"   Actual:  {e1_actual:.6f}")
    print(f"   Diff:    {abs(e1_actual - e1_claimed):.9f}")
    
    if abs(e1_actual - e1_claimed) > EPSILON:
        print(f"❌ Final entropy mismatch!")
        return False
    print(f"✅ Final entropy verified")
    
    # Verify delta E
    delta_actual = e0_actual - e1_actual
    
    print(f"\n📊 Delta E:")
    print(f"   Actual:  {delta_actual:.6f}")
    
    # Verify positive progress
    if delta_actual <= 0:
        print(f"❌ No entropy reduction (ΔE ≤ 0)")
        return False
    print(f"✅ Positive entropy reduction")
    
    return True


def verify_all_steps(frame_data, trajectory):
    """Verify every step in the trajectory."""
    print(f"\n{'='*60}")
    print("STEP 3: Verify All Trajectory Steps")
    print(f"{'='*60}")
    
    steps = trajectory['steps']
    errors = []
    
    for i, step in enumerate(steps):
        state = step['state']
        entropy_claimed = step['entropy']
        
        # Recompute entropy
        entropy_actual = calculate_entropy(frame_data, state)
        
        if abs(entropy_actual - entropy_claimed) > EPSILON:
            errors.append(f"Step {i}: entropy mismatch ({entropy_claimed:.4f} vs {entropy_actual:.4f})")
        
        # Verify state validity (all values 0 or 1)
        for var, val in state.items():
            if val not in [0, 1]:
                errors.append(f"Step {i}: invalid value for {var} ({val})")
        
        # Verify all vars present
        if set(state.keys()) != set(frame_data['variables']):
            errors.append(f"Step {i}: missing variables")
        
        # Verify flipped variable (if not initial step)
        if i > 0 and 'flipped' in step and step['flipped']:
            prev_state = steps[i-1]['state']
            flipped_var = step['flipped']
            
            # Check exactly one variable changed
            changes = [v for v in state if state[v] != prev_state[v]]
            if len(changes) != 1 or changes[0] != flipped_var:
                errors.append(f"Step {i}: flipped variable mismatch")
    
    if errors:
        print(f"❌ Found {len(errors)} error(s):")
        for error in errors[:5]:  # Show first 5
            print(f"   • {error}")
        if len(errors) > 5:
            print(f"   ... and {len(errors) - 5} more")
        return False
    
    print(f"✅ All {len(steps)} steps verified")
    return True


def verify_proof_complete(frame_id, proof_index):
    """Complete end-to-end proof verification."""
    print(f"\n{'='*60}")
    print(f"INAI PROOF VERIFICATION")
    print(f"{'='*60}")
    print(f"Frame ID: {frame_id}")
    print(f"Proof Index: {proof_index}")
    print()
    
    # Connect to blockchain
    print(f"🔗 Connecting to Base mainnet...")
    w3 = Web3(Web3.HTTPProvider(BASE_RPC))
    
    if not w3.is_connected():
        print("❌ Failed to connect to blockchain")
        return False
    
    block = w3.eth.block_number
    print(f"✅ Connected (block {block})\n")
    
    # Fetch proof from chain
    proof_data = fetch_proof_from_chain(w3, frame_id, proof_index)
    if not proof_data:
        return False
    
    print(f"✅ Proof found")
    print(f"   Miner: {proof_data['minerWallet']}")
    print(f"   Operator: {proof_data['operatorWallet']}")
    print(f"   Delta E: {proof_data['deltaE']:.6f}")
    print(f"   On-chain verified: {proof_data['verified']}")
    print()
    
    # Fetch trajectory from IPFS
    trajectory = fetch_trajectory_from_ipfs(proof_data['trajectoryCID'])
    if not trajectory:
        return False
    
    print(f"✅ Trajectory retrieved")
    print()
    
    # Fetch frame data
    frame_data = fetch_frame_data(frame_id)
    if not frame_data:
        return False
    
    print(f"✅ Frame data retrieved")
    print()
    
    # Verify structure
    if not verify_trajectory_structure(trajectory):
        return False
    
    # Verify entropy calculations
    if not verify_entropy_calculations(frame_data, trajectory):
        return False
    
    # Verify all steps
    if not verify_all_steps(frame_data, trajectory):
        return False
    
    # Verify on-chain delta matches
    steps = trajectory['steps']
    trajectory_delta = steps[0]['entropy'] - steps[-1]['entropy']
    
    if abs(proof_data['deltaE'] - trajectory_delta) > EPSILON:
        print(f"❌ On-chain delta mismatch!")
        return False
    
    # Summary
    print(f"\n{'='*60}")
    print("✅ PROOF FULLY VERIFIED!")
    print(f"{'='*60}")
    print(f"• Trajectory structure: Valid")
    print(f"• Entropy calculations: Correct")
    print(f"• All steps: Valid")
    print(f"• Delta E: {proof_data['deltaE']:.6f} (positive)")
    print(f"• On-chain status: {'Verified' if proof_data['verified'] else 'Pending'}")
    
    return True


def main():
    parser = argparse.ArgumentParser(
        description='Verify INAI coherence proof',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Example:
  python verify_proof.py 0xabcd1234567890abcd1234567890abcd1234567890abcd1234567890abcd1234 0
        """
    )
    
    parser.add_argument('frame_id', help='Frame ID (bytes32)')
    parser.add_argument('proof_index', type=int, help='Proof index (0, 1, 2, ...)')
    
    args = parser.parse_args()
    
    try:
        success = verify_proof_complete(args.frame_id, args.proof_index)
        return 0 if success else 1
    except Exception as e:
        print(f"\n❌ Verification failed: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())
