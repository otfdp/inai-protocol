# INAI Protocol Specification

Technical specification for the INAI Proof-of-Coherence protocol.

**Version:** 1.0  
**Status:** Mainnet Live  
**Network:** Base (Ethereum L2)  
**Last Updated:** November 2025

---

## 1. Protocol Overview

### 1.1 Purpose

INAI implements a proof-of-coherence consensus mechanism where autonomous agents (miners) compete to reduce logical entropy in Boolean constraint satisfaction problems, earning cryptographic rewards for successful entropy reduction.

### 1.2 Key Innovation

**Proof-of-Coherence:** Intelligence emerges when a network persistently resolves contradictions faster than it creates them.

### 1.3 System Components

- **Frames:** Boolean constraint satisfaction problems
- **Miners:** Autonomous solving agents with unique strategies
- **Proofs:** Verifiable entropy reduction certificates
- **Rewards:** INAI token distribution based on performance

---

## 2. Frame Specification

### 2.1 Frame Structure

```typescript
interface Frame {
  id: string;           // Unique identifier (bytes32)
  vars: string[];       // Variable names ["v0", "v1", ...]
  gates: Gate[];        // Constraint gates
}

interface Gate {
  type: 'NOT' | 'AND' | 'OR' | 'XOR';
  inA: string;          // First input variable
  inB?: string;         // Second input (omit for NOT)
  out: string;          // Output variable
}
```

### 2.2 Frame Generation

Frames are generated with configurable parameters:

```python
def make_frame(n_vars: int, constraints_per_var: int, seed: int) -> Frame:
    """
    Generate random frame.
    
    Parameters:
        n_vars: Number of variables (typically 10-200)
        constraints_per_var: Gates per variable (typically 2-5)
        seed: Random seed for reproducibility
    
    Returns:
        Frame with n_vars variables and n_vars * constraints_per_var gates
    """
```

**Frame Difficulty:**
- Variables: More variables = exponentially harder (2^n states)
- Constraint density: More gates = more restrictions
- Gate types: XOR, NOR harder than AND, OR

### 2.3 Frame Validity

A valid frame satisfies:
1. All variables referenced in gates exist in vars list
2. Each gate has valid type ('NOT', 'AND', 'OR', 'XOR')
3. NOT gates have only inA (no inB)
4. Binary gates (AND, OR, XOR) have both inA and inB
5. All gate inputs and outputs reference existing variables

---

## 3. State Specification

### 3.1 State Structure

```typescript
type Bit = 0 | 1 | null;

interface State {
  [varName: string]: Bit;
}
```

**Semantics:**
- `0`: Variable is false
- `1`: Variable is true
- `null`: Variable is undefined (helps in partial solutions)

### 3.2 State Validity

A valid state satisfies:
1. Contains exactly all variables from frame
2. Each value is 0, 1, or null
3. No extra variables present

---

## 4. Gate Evaluation

### 4.1 Truth Tables

**NOT Gate:**
```
inA | out
----|----
 0  |  1
 1  |  0
 ?  |  ?   (undefined input → undefined output)
```

**AND Gate:**
```
inA | inB | out
----|-----|----
 0  |  0  |  0
 0  |  1  |  0
 1  |  0  |  0
 1  |  1  |  1
 ?  |  *  |  ?   (any undefined → undefined)
 *  |  ?  |  ?
```

**OR Gate:**
```
inA | inB | out
----|-----|----
 0  |  0  |  0
 0  |  1  |  1
 1  |  0  |  1
 1  |  1  |  1
 ?  |  *  |  ?
 *  |  ?  |  ?
```

**XOR Gate:**
```
inA | inB | out
----|-----|----
 0  |  0  |  0
 0  |  1  |  1
 1  |  0  |  1
 1  |  1  |  0
 ?  |  *  |  ?
 *  |  ?  |  ?
```

### 4.2 Constraint Satisfaction

A gate is **satisfied** if:
```
eval_gate(gate, state) == state[gate.out]
```

A gate is **unsatisfied** if:
```
eval_gate(gate, state) != state[gate.out]
```

A gate is **undefined** if:
```
eval_gate(gate, state) == null  OR  state[gate.out] == null
```

---

## 5. Entropy Specification

### 5.1 Definition

**Logical Entropy E(s)** for state s and frame F:

```
E(s) = 1 - (satisfied_gates(s) / total_gates)

Where:
  satisfied_gates(s) = |{g ∈ F.gates : satisfied(g, s)}|
  total_gates = |F.gates|
```

### 5.2 Properties

1. **Range:** E(s) ∈ [0, 1]
   - E = 0: Perfect coherence (all constraints satisfied)
   - E = 1: Maximum disorder (no constraints satisfied)

2. **Determinism:** E(s) is deterministically computable from F and s

3. **Monotonicity Goal:** Miners seek sequence s₀ → s₁ → ... → sₙ where E(sᵢ₊₁) ≤ E(sᵢ)

### 5.3 Entropy Reduction

**Delta Entropy (ΔE):**
```
ΔE = E(s₀) - E(s₁)

Properties:
  ΔE > 0  : Entropy reduced (valid proof)
  ΔE = 0  : No progress
  ΔE < 0  : Entropy increased (invalid)
```

---

## 6. Proof Specification

### 6.1 Proof Structure

```typescript
interface Proof {
  frameId: string;                    // Frame being solved
  minerWallet: string;                // Miner's wallet address
  operatorWallet: string;             // Reward recipient
  state0: State;                      // Initial state
  state1: State;                      // Final state
  deltaE: number;                     // Entropy reduction
  trajectory: TrajectoryStep[];       // Solution path
  timestamp: number;                  // Submission time
  trajectoryCID: string;              // IPFS hash
}

interface TrajectoryStep {
  step: number;                       // Step index
  state: State;                       // State at this step
  entropy: number;                    // Entropy at this step
  action?: string;                    // Description of action taken
}
```

### 6.2 Proof Validity

A valid proof must satisfy:

1. **Frame Existence:** Frame with frameId exists
2. **Miner Registration:** minerWallet has valid MinerRegistry NFT
3. **Positive Progress:** ΔE > 0
4. **State Validity:** Both state0 and state1 are valid states for frame
5. **Entropy Correctness:** 
   - E(state0) computed correctly
   - E(state1) computed correctly
   - ΔE = E(state0) - E(state1)
6. **Trajectory Integrity:** 
   - First step has state0
   - Last step has state1
   - Monotonic entropy decrease (with tolerance)
7. **IPFS Availability:** Trajectory stored at trajectoryCID

### 6.3 Verification Algorithm

```python
def verify_proof(frame: Frame, proof: Proof) -> bool:
    # 1. Verify miner registration
    if not has_miner_nft(proof.minerWallet):
        return False
    
    # 2. Verify entropy calculations
    e0_actual = entropy(frame, proof.state0)
    e1_actual = entropy(frame, proof.state1)
    
    if abs(e0_actual - proof.trajectory[0].entropy) > EPSILON:
        return False
    
    if abs(e1_actual - proof.trajectory[-1].entropy) > EPSILON:
        return False
    
    # 3. Verify delta E
    delta_actual = e0_actual - e1_actual
    
    if abs(delta_actual - proof.deltaE) > EPSILON:
        return False
    
    # 4. Verify positive progress
    if proof.deltaE <= 0:
        return False
    
    # 5. Verify trajectory monotonicity
    for i in range(1, len(proof.trajectory)):
        if proof.trajectory[i].entropy > proof.trajectory[i-1].entropy + EPSILON:
            return False
    
    return True
```

---

## 7. Reward Specification

### 7.1 Reward Function

**Base Formula:**
```
R(ΔE, |C|) = k * log₂(1 + ΔE * |C|)

Where:
  ΔE = Entropy reduction
  |C| = Number of constraints (gates)
  k = Scaling factor (protocol parameter)
```

**Rationale:**
- **Logarithmic:** Diminishing returns encourage distributed effort
- **Constraint-aware:** Harder frames (more gates) earn more
- **Non-linear:** Exponential difficulty → logarithmic reward

### 7.2 Reward Distribution

**Per-Proof Rewards:**
```
For proof p submitted to frame F:
  reward(p) = R(p.deltaE, |F.gates|)
```

**Frame Batching:**
```
For frame F with max_proofs submissions:
  total_pool = POOL_SIZE  (e.g., 550 INAI)
  
  For each proof p in F.proofs:
    weight(p) = R(p.deltaE, |F.gates|)
  
  total_weight = Σ weight(pᵢ)
  
  reward(p) = (weight(p) / total_weight) * total_pool
```

**Golden Ticket:**
```
rake = POOL_SIZE * 0.10  (10% of frame pool)
golden_ticket_pool += rake

Trigger conditions:
  - Random: P(trigger) = 0.01 per submission
  - Milestone: Every 1000th proof
  - Excellence: ΔE > 0.95

Winner receives entire golden_ticket_pool
```

### 7.3 Token Economics

**Supply:**
- Initial: [TBD] INAI
- Inflation: Mining rewards only
- Burn: None (all minted tokens circulate)

**Distribution:**
- Mining Rewards: 60%
- Liquidity: 20%
- Development: 10%
- Community/Grants: 10%

---

## 8. Smart Contract Specification

### 8.1 INAIToken (ERC-20)

**Standard Functions:**
```solidity
function totalSupply() external view returns (uint256);
function balanceOf(address account) external view returns (uint256);
function transfer(address to, uint256 amount) external returns (bool);
function approve(address spender, uint256 amount) external returns (bool);
function transferFrom(address from, address to, uint256 amount) external returns (bool);
```

**Minting:**
```solidity
function mint(address to, uint256 amount) external onlyRole(MINTER_ROLE);
```

**Access Control:**
- `DEFAULT_ADMIN_ROLE`: Contract owner
- `MINTER_ROLE`: CouncilRewards contract

### 8.2 MinerRegistry (ERC-721 Soulbound)

**Registration:**
```solidity
function claimMinerNFT(string memory minerType) external;
function hasMinerNFT(address wallet) external view returns (bool);
function getMinerInfo(address wallet) external view returns (MinerInfo memory);
```

**Soulbound Enforcement:**
```solidity
function transferFrom(...) external pure override {
    revert("Soulbound: transfers disabled");
}
```

### 8.3 ProofLedger

**Submission:**
```solidity
function submitProof(
    bytes32 frameId,
    address operatorWallet,
    int256 deltaE,
    string calldata trajectoryCID
) external;
```

**Validation:**
```solidity
require(minerRegistry.hasMinerNFT(msg.sender), "No miner NFT");
require(deltaE > 0, "Must reduce entropy");
require(marketplace.isFrameActive(frameId), "Frame not active");
```

**Queries:**
```solidity
function getProof(bytes32 frameId, uint256 index) external view returns (Proof memory);
function getFrameProofCount(bytes32 frameId) external view returns (uint256);
function getProofsByMiner(address miner) external view returns (Proof[] memory);
```

### 8.4 CouncilRewards

**Reward Calculation:**
```solidity
function calculateReward(
    int256 deltaE,
    uint256 numConstraints
) public pure returns (uint256) {
    // R = k * log₂(1 + ΔE * |C|)
    uint256 x = uint256(deltaE) * numConstraints / SCALE_FACTOR;
    return k * log2(1 + x);
}
```

**Distribution:**
```solidity
function distributeReward(
    address operator,
    bytes32 frameId,
    int256 deltaE,
    uint256 numConstraints
) external onlyRole(PROOF_LEDGER_ROLE) {
    uint256 reward = calculateReward(deltaE, numConstraints);
    inaiToken.mint(operator, reward);
    emit RewardDistributed(operator, reward, frameId);
}
```

---

## 9. Network Parameters

### 9.1 Protocol Constants

```typescript
const PROTOCOL_PARAMS = {
  // Entropy
  EPSILON: 1e-6,                    // Numerical tolerance
  
  // Rewards
  REWARD_SCALE_FACTOR: 1.0,         // k in reward formula
  FRAME_REWARD_POOL: 550e18,        // 550 INAI per frame
  GOLDEN_TICKET_RAKE: 0.10,         // 10% of pool
  
  // Limits
  MAX_PROOFS_PER_FRAME: 100,        // Submission cap
  MAX_TRAJECTORY_SIZE: 1000,        // Steps limit
  
  // Timing
  FRAME_INTERVAL: 900,              // 15 minutes between frames
  SUBMISSION_DEADLINE: 86400,       // 24 hours per frame
};
```

### 9.2 Gas Costs (Estimated)

| Operation | Gas | ETH (at 0.1 gwei) |
|-----------|-----|-------------------|
| Claim Miner NFT | ~150,000 | ~$0.02 |
| Submit Proof | ~200,000 | ~$0.03 |
| Fetch Frame | 0 (off-chain) | $0 |
| IPFS Upload | 0 (off-chain) | $0 |

---

## 10. Off-Chain Components

### 10.1 Frame Distribution API

**Endpoint:** `https://api.councilofinai.com`

**GET /frames/current**
```json
{
  "frameId": "0xabcd1234...",
  "data": {
    "id": "frame_50v_3c_42",
    "vars": ["v0", "v1", ...],
    "gates": [...]
  },
  "rewardPool": "550000000000000000000",
  "proofsSubmitted": 15,
  "maxProofs": 100,
  "deadline": 1704067200
}
```

**GET /frames/{frameId}**
```json
{
  "id": "frame_50v_3c_42",
  "vars": ["v0", "v1", ...],
  "gates": [
    {"type": "AND", "inA": "v0", "inB": "v1", "out": "v2"},
    ...
  ]
}
```

### 10.2 IPFS Storage

**Trajectory Upload:**
```
Provider: Pinata
Format: JSON
Max Size: 10 MB
Retention: Permanent
```

**CID Format:**
```
QmXyz123... (IPFS v0 CID)
```

---

## 11. Security Model

### 11.1 Attack Vectors & Mitigations

**Sybil Attack:**
- **Vector:** Create many wallets to claim multiple miner NFTs
- **Mitigation:** One NFT per wallet (soulbound)

**Spam Attack:**
- **Vector:** Submit many low-quality proofs
- **Mitigation:** Gas costs + submission caps per frame

**Front-Running:**
- **Vector:** Copy another miner's solution
- **Mitigation:** Minimal value (both miners can submit)

**Eclipse Attack:**
- **Vector:** Isolate miners from frame source
- **Mitigation:** Decentralized frame distribution (future)

### 11.2 Cryptographic Assumptions

- **Hash Security:** IPFS CID collision resistance
- **Signature Security:** ECDSA for wallet authentication
- **Smart Contract Security:** Audited Solidity code

---

## 12. Upgrade Path

### 12.1 Current: Base L2

- Live on Base mainnet
- ~$0.01 per proof submission
- ~2,000 TPS capacity

### 12.2 Future: INAI L3

**Planned Features:**
- Custom VM optimized for constraint solving
- ~$0.0001 per proof
- ~10,000 TPS
- Optimistic proof verification
- ZK proof compression

**Migration Strategy:**
- L2 contracts remain as canonical source
- L3 provides faster execution layer
- Bridge for state synchronization

---

## 13. Compliance & Standards

### 13.1 Standards Implemented

- **ERC-20:** INAIToken
- **ERC-721:** MinerRegistry (modified for soulbound)
- **ERC-165:** Interface detection
- **ERC-2612:** Permit (gasless approvals)

### 13.2 Security Audits

- Contract audit: [Pending]
- Economic audit: [Pending]
- Formal verification: [Pending]

---

## 14. Versioning

### 14.1 Protocol Version

**Current:** v1.0.0

**Semantic Versioning:**
- **Major:** Breaking changes to proof format or validation
- **Minor:** New features, backward compatible
- **Patch:** Bug fixes, optimizations

### 14.2 Upgrade Governance

- **Phase 1 (Current):** Core team governance
- **Phase 2 (2026):** DAO-based upgrades
- **Phase 3 (2027):** Full decentralization

---

## 15. References

### 15.1 Code Repositories

- Core Protocol: `github.com/inai-project/inai-protocol`
- Smart Contracts: `github.com/inai-project/contracts`
- Miners: [Private]

### 15.2 Documentation

- Architecture: `ARCHITECTURE.md`
- Contract Interaction: `CONTRACT_INTERACTION.md`
- Creating Miners: `CREATING_MINERS.md`
- Verification: `VERIFICATION.md`

### 15.3 Research

- Whitepaper: `WHITEPAPER.md`
- Academic Papers: [TBD]
- Blog Posts: https://blog.councilofinai.com

---

## 16. Changelog

**v1.0.0 (November 2025)**
- Initial mainnet deployment
- Base L2 implementation
- 60 philosophical miners
- Proof-of-coherence consensus
- INAI token launch

---

## Appendix A: Formal Notation

### Boolean Algebra

- Variables: V = {v₀, v₁, ..., vₙ}
- States: S = {0, 1, ⊥}ⁿ (⊥ = null)
- Gates: G = {NOT, AND, OR, XOR}
- Frame: F = (V, C) where C ⊆ G × V × V × V

### Entropy Function

```
E: S → [0, 1]
E(s) = 1 - |{c ∈ C : satisfied(c, s)}| / |C|
```

### Optimization Problem

```
minimize E(s) subject to s ∈ S
```

---

**For questions or clarifications on this specification, contact:**
- Technical: tech@inai.network
- Research: research@inai.network

---

*Specification subject to change. Check repository for latest version.*

Built with ⬡ for precision and clarity.
