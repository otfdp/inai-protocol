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

# Add core to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.logic import Frame, Gate, entropy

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
        'vars': ['v0', 'v1', 'v2'],
        'gates': [
            {'type': 'AND', 'inA': 'v0', 'inB': 'v1', 'out': 'v2'},
            {'type': 'OR', 'inA': 'v0', 'inB': 'v1', 'out': 'v2'}
        ]
    }


def verify_trajectory_structure(trajectory):
    """Verify trajectory has required fields."""
    print(f"\n{'='*60}")
    print("STEP 1: Verify Trajectory Structure")
    print(f"{'='*60}")
    
    required_fields = ['state0', 'state1', 'deltaE', 'steps', 'history']
    
    for field in required_fields:
        if field not in trajectory:
            print(f"❌ Missing field: {field}")
            return False
        print(f"✅ Has field: {field}")
    
    # Check history is a list
    if not isinstance(trajectory['history'], list):
        print(f"❌ History must be a list")
        return False
    
    print(f"✅ History has {len(trajectory['history'])} steps")
    
    # Check monotonic entropy decrease (with tolerance)
    print(f"\n📉 Checking entropy monotonicity...")
    entropies = [step['entropy'] for step in trajectory['history']]
    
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
    
    # Create frame object
    frame = Frame(
        id=frame_data['id'],
        vars=frame_data['vars'],
        gates=[Gate(**g) for g in frame_data['gates']]
    )
    
    # Verify initial entropy
    state0 = trajectory['state0']
    e0_claimed = trajectory['history'][0]['entropy']
    e0_actual = entropy(frame, state0)
    
    print(f"\n🔢 Initial Entropy:")
    print(f"   Claimed: {e0_claimed:.6f}")
    print(f"   Actual:  {e0_actual:.6f}")
    print(f"   Diff:    {abs(e0_actual - e0_claimed):.9f}")
    
    if abs(e0_actual - e0_claimed) > EPSILON:
        print(f"❌ Initial entropy mismatch!")
        return False
    print(f"✅ Initial entropy verified")
    
    # Verify final entropy
    state1 = trajectory['state1']
    e1_claimed = trajectory['history'][-1]['entropy']
    e1_actual = entropy(frame, state1)
    
    print(f"\n🔢 Final Entropy:")
    print(f"   Claimed: {e1_claimed:.6f}")
    print(f"   Actual:  {e1_actual:.6f}")
    print(f"   Diff:    {abs(e1_actual - e1_claimed):.9f}")
    
    if abs(e1_actual - e1_claimed) > EPSILON:
        print(f"❌ Final entropy mismatch!")
        return False
    print(f"✅ Final entropy verified")
    
    # Verify delta E
    delta_claimed = trajectory['deltaE']
    delta_actual = e0_actual - e1_actual
    
    print(f"\n📊 Delta E:")
    print(f"   Claimed: {delta_claimed:.6f}")
    print(f"   Actual:  {delta_actual:.6f}")
    print(f"   Diff:    {abs(delta_actual - delta_claimed):.9f}")
    
    if abs(delta_actual - delta_claimed) > EPSILON:
        print(f"❌ Delta E mismatch!")
        return False
    print(f"✅ Delta E verified")
    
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
    
    frame = Frame(
        id=frame_data['id'],
        vars=frame_data['vars'],
        gates=[Gate(**g) for g in frame_data['gates']]
    )
    
    errors = []
    
    for i, step in enumerate(trajectory['history']):
        state = step['state']
        entropy_claimed = step['entropy']
        
        # Recompute entropy
        entropy_actual = entropy(frame, state)
        
        if abs(entropy_actual - entropy_claimed) > EPSILON:
            errors.append(f"Step {i}: entropy mismatch")
        
        # Verify state validity
        for var, val in state.items():
            if val not in [0, 1, None]:
                errors.append(f"Step {i}: invalid value for {var}")
        
        # Verify all vars present
        if set(state.keys()) != set(frame.vars):
            errors.append(f"Step {i}: missing variables")
    
    if errors:
        print(f"❌ Found {len(errors)} error(s):")
        for error in errors[:5]:  # Show first 5
            print(f"   • {error}")
        if len(errors) > 5:
            print(f"   ... and {len(errors) - 5} more")
        return False
    
    print(f"✅ All {len(trajectory['history'])} steps verified")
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
