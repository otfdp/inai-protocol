"""
INAI Proof Verification
Deterministically verifies entropy reduction proofs
"""

from typing import Dict, Optional
from logic import Frame, entropy
import math

Bit = int

def verify(
    frame: Frame,
    claimed_e0: float,
    final_state: Dict[str, Optional[Bit]],
    claimed_delta: float,
    tolerance: float = 1e-6
) -> dict:
    """
    Deterministically verify a coherence proof
    
    Args:
        frame: The logic frame
        claimed_e0: Initial entropy claimed by processor
        final_state: Final state submitted in proof
        claimed_delta: Claimed entropy reduction (ΔE)
        tolerance: Numerical tolerance for floating point comparison
    
    Returns:
        dict with keys: verified (bool), actual_e1, actual_delta, error
    """
    try:
        # Recompute final entropy from submitted state
        actual_e1 = entropy(frame, final_state)
        actual_delta = claimed_e0 - actual_e1
        
        # Verify delta matches within tolerance
        delta_match = abs(actual_delta - claimed_delta) < tolerance
        
        # Verify positive progress
        positive_progress = actual_delta > 0
        
        verified = delta_match and positive_progress
        
        return {
            "verified": verified,
            "actual_e1": actual_e1,
            "actual_delta": actual_delta,
            "claimed_delta": claimed_delta,
            "delta_match": delta_match,
            "positive_progress": positive_progress,
            "error": None if verified else (
                "negative_delta" if not positive_progress else "delta_mismatch"
            )
        }
    except Exception as e:
        return {
            "verified": False,
            "actual_e1": None,
            "actual_delta": None,
            "claimed_delta": claimed_delta,
            "delta_match": False,
            "positive_progress": False,
            "error": str(e)
        }

def verify_certificate(cert: dict, frame: Frame) -> dict:
    """
    Verify a complete coherence certificate
    
    Certificate format:
    {
        "frame_id": str,
        "state0": dict,
        "state1": dict,
        "e0": float,
        "e1": float,
        "deltaE": float,
        "iters": int,
        "compute_ms": float
    }
    """
    if cert["frame_id"] != frame.id:
        return {"verified": False, "error": "frame_id_mismatch"}
    
    # Verify initial entropy
    actual_e0 = entropy(frame, cert["state0"])
    if abs(actual_e0 - cert["e0"]) > 1e-6:
        return {
            "verified": False,
            "error": "e0_mismatch",
            "actual_e0": actual_e0,
            "claimed_e0": cert["e0"]
        }
    
    # Verify final entropy and delta
    return verify(frame, cert["e0"], cert["state1"], cert["deltaE"])

def compute_reward(delta_e: float, num_constraints: int, k: float = 1.0) -> float:
    """
    Compute reward according to INAI reward curve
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
