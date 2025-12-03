"""
INAI Proof Verification
Deterministically verifies entropy reduction proofs

Works with production trajectory format:
{
    "frameCID": "Qm...",
    "minerName": "EternalismCoherence",
    "initialState": {"v0": 0, "v1": 1},
    "finalState": {"v0": 1, "v1": 1},
    "initialEntropy": 0.7,
    "finalEntropy": 0.3,
    "deltaE": 0.4,
    "trajectory": [...],
    "computeMs": 123.45
}
"""

import math
import json
import argparse
import requests
from typing import Dict, Any, Optional
from logic import Frame, Constraint, entropy

TOLERANCE = 1e-6
IPFS_GATEWAY = "https://gateway.pinata.cloud/ipfs"


def verify_entropy(
    frame: Frame,
    state: Dict[str, int],
    claimed_entropy: float
) -> Dict[str, Any]:
    """
    Verify a single entropy calculation.
    
    Args:
        frame: The logic frame
        state: Variable state to verify
        claimed_entropy: Claimed entropy value
    
    Returns:
        Verification result dict
    """
    actual = entropy(frame, state)
    match = abs(actual - claimed_entropy) < TOLERANCE
    
    return {
        'verified': match,
        'actual': actual,
        'claimed': claimed_entropy,
        'diff': abs(actual - claimed_entropy)
    }


def verify_proof(
    frame: Frame,
    initial_state: Dict[str, int],
    final_state: Dict[str, int],
    claimed_e0: float,
    claimed_e1: float,
    claimed_delta: float
) -> Dict[str, Any]:
    """
    Verify a complete proof.
    
    Args:
        frame: The logic frame
        initial_state: Initial variable state
        final_state: Final variable state
        claimed_e0: Claimed initial entropy
        claimed_e1: Claimed final entropy
        claimed_delta: Claimed entropy reduction
    
    Returns:
        Verification result dict
    """
    # Verify initial entropy
    actual_e0 = entropy(frame, initial_state)
    e0_match = abs(actual_e0 - claimed_e0) < TOLERANCE
    
    # Verify final entropy
    actual_e1 = entropy(frame, final_state)
    e1_match = abs(actual_e1 - claimed_e1) < TOLERANCE
    
    # Verify delta
    actual_delta = actual_e0 - actual_e1
    delta_match = abs(actual_delta - claimed_delta) < TOLERANCE
    
    # Check positive progress
    positive_progress = actual_delta > 0
    
    verified = e0_match and e1_match and delta_match and positive_progress
    
    return {
        'verified': verified,
        'e0': {
            'actual': actual_e0,
            'claimed': claimed_e0,
            'match': e0_match
        },
        'e1': {
            'actual': actual_e1,
            'claimed': claimed_e1,
            'match': e1_match
        },
        'deltaE': {
            'actual': actual_delta,
            'claimed': claimed_delta,
            'match': delta_match
        },
        'positive_progress': positive_progress,
        'error': None if verified else (
            'e0_mismatch' if not e0_match else
            'e1_mismatch' if not e1_match else
            'delta_mismatch' if not delta_match else
            'negative_delta'
        )
    }


def verify_trajectory(
    frame: Frame,
    trajectory: list
) -> Dict[str, Any]:
    """
    Verify every step in a trajectory.
    
    Args:
        frame: The logic frame
        trajectory: List of trajectory steps
    
    Returns:
        Verification result dict
    """
    errors = []
    
    for i, step in enumerate(trajectory):
        state = step.get('state', {})
        claimed_entropy = step.get('entropy')
        
        if claimed_entropy is not None:
            actual = entropy(frame, state)
            if abs(actual - claimed_entropy) > TOLERANCE:
                errors.append({
                    'step': i,
                    'actual': actual,
                    'claimed': claimed_entropy
                })
    
    # Check monotonic decrease
    entropies = [s.get('entropy', 0) for s in trajectory if 'entropy' in s]
    monotonic = True
    for i in range(1, len(entropies)):
        if entropies[i] > entropies[i-1] + TOLERANCE:
            monotonic = False
            errors.append({
                'step': i,
                'error': 'entropy_increased',
                'prev': entropies[i-1],
                'current': entropies[i]
            })
    
    return {
        'verified': len(errors) == 0,
        'total_steps': len(trajectory),
        'errors': errors,
        'monotonic': monotonic
    }


def verify_certificate(cert: Dict[str, Any], frame: Frame) -> Dict[str, Any]:
    """
    Verify a complete coherence certificate from IPFS.
    
    Certificate format (production):
    {
        "frameCID": "Qm...",
        "minerName": "...",
        "initialState": {...},
        "finalState": {...},
        "initialEntropy": float,
        "finalEntropy": float,
        "deltaE": float,
        "trajectory": [...],
        "computeMs": float
    }
    """
    initial_state = cert.get('initialState', cert.get('initial_state', {}))
    final_state = cert.get('finalState', cert.get('final_state', {}))
    e0 = cert.get('initialEntropy', cert.get('e0', 0))
    e1 = cert.get('finalEntropy', cert.get('e1', 0))
    delta = cert.get('deltaE', 0)
    trajectory = cert.get('trajectory', [])
    
    # Verify proof
    proof_result = verify_proof(frame, initial_state, final_state, e0, e1, delta)
    
    # Verify trajectory if present
    traj_result = None
    if trajectory:
        traj_result = verify_trajectory(frame, trajectory)
    
    return {
        'verified': proof_result['verified'] and (traj_result is None or traj_result['verified']),
        'proof': proof_result,
        'trajectory': traj_result
    }


def compute_reward(delta_e: float, num_constraints: int, k: float = 1.0) -> float:
    """
    Compute reward according to INAI reward curve.
    r = k * log2(1 + ΔE * |C|)
    
    Args:
        delta_e: Entropy reduction achieved
        num_constraints: Number of constraints in frame
        k: Reward scaling factor
    
    Returns:
        Reward value (non-negative float)
    """
    if delta_e <= 0:
        return 0.0
    return k * math.log2(1.0 + delta_e * num_constraints)


def fetch_from_ipfs(cid: str) -> Optional[Dict]:
    """Fetch JSON from IPFS."""
    url = f"{IPFS_GATEWAY}/{cid}"
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"Failed to fetch {cid}: {e}")
        return None


# CLI interface
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="INAI Proof Verification")
    parser.add_argument("--frame", required=True, help="Frame CID or path")
    parser.add_argument("--trajectory", required=True, help="Trajectory CID or path")
    
    args = parser.parse_args()
    
    # Load frame
    if args.frame.startswith('Qm'):
        frame_data = fetch_from_ipfs(args.frame)
    else:
        with open(args.frame) as f:
            frame_data = json.load(f)
    
    if not frame_data:
        print("Failed to load frame")
        exit(1)
    
    frame = Frame.from_dict(frame_data)
    
    # Load trajectory/certificate
    if args.trajectory.startswith('Qm'):
        cert = fetch_from_ipfs(args.trajectory)
    else:
        with open(args.trajectory) as f:
            cert = json.load(f)
    
    if not cert:
        print("Failed to load trajectory")
        exit(1)
    
    # Verify
    result = verify_certificate(cert, frame)
    
    print(f"\n{'='*60}")
    print("VERIFICATION RESULT")
    print(f"{'='*60}")
    print(f"Verified: {'✓' if result['verified'] else '✗'}")
    
    print(f"\nProof:")
    print(f"  E0: {result['proof']['e0']['actual']:.4f} (claimed {result['proof']['e0']['claimed']:.4f})")
    print(f"  E1: {result['proof']['e1']['actual']:.4f} (claimed {result['proof']['e1']['claimed']:.4f})")
    print(f"  ΔE: {result['proof']['deltaE']['actual']:.4f}")
    print(f"  Positive progress: {'✓' if result['proof']['positive_progress'] else '✗'}")
    
    if result['trajectory']:
        print(f"\nTrajectory:")
        print(f"  Steps: {result['trajectory']['total_steps']}")
        print(f"  Monotonic: {'✓' if result['trajectory']['monotonic'] else '✗'}")
        print(f"  Errors: {len(result['trajectory']['errors'])}")
    
    if result['proof'].get('error'):
        print(f"\nError: {result['proof']['error']}")
