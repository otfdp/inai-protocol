# INAI Protocol Specification

Technical specification for the INAI Proof-of-Coherence protocol.

**Version:** 1.0  
**Status:** Mainnet Live  
**Network:** Base (Ethereum L2)  
**Last Updated:** December 2025

---

## 1. Protocol Overview

### 1.1 Purpose

INAI implements a proof-of-coherence consensus mechanism where autonomous agents (miners) compete to reduce logical entropy in Boolean constraint satisfaction problems, earning cryptographic rewards for successful entropy reduction.

### 1.2 Key Innovation

**Proof-of-Coherence:** Intelligence emerges when a network persistently resolves contradictions faster than it creates them.

### 1.3 System Components

- **Frames:** Boolean constraint satisfaction problems
- **Miners:** Autonomous solving agents with unique philosophical strategies
- **Proofs:** Verifiable entropy reduction certificates
- **Rewards:** INAI token distribution based on performance

---

## 2. Frame Specification

### 2.1 Frame Structure

```typescript
interface Frame {
  id: string;                    // Unique identifier
  variables: string[];           // Variable names ["v0", "v1", ...]
  constraints: Constraint[];     // Constraint definitions
  initial_state?: State;         // Optional starting state
  metadata?: FrameMetadata;      // Optional metadata
}

interface Constraint {
  id: string;                    // Constraint identifier
  type: ConstraintType;          // Constraint type (see 2.2)
  inputs: string[];              // Input variables [A] or [A, B]
  expected: boolean;             // Expected result (true or false)
}

interface FrameMetadata {
  num_variables: number;
  num_constraints: number;
  initial_entropy: number;
  ratio: number;                 // variables / constraints
  generator?: string;
}
```

### 2.2 Constraint Types

| Type | Arity | Logic | Description |
|------|-------|-------|-------------|
| `must_true` | 1 | A = 1 | Variable must be true |
| `must_false` | 1 | A = 0 | Variable must be false |
| `and` | 2 | A ∧ B | Both inputs true |
| `or` | 2 | A ∨ B | At least one input true |
| `xor` | 2 | A ⊕ B | Exactly one input true |
| `nand` | 2 | ¬(A ∧ B) | Not both true |
| `nor` | 2 | ¬(A ∨ B) | Neither true |
| `implies` | 2 | A → B | If A then B |
| `equivalence` | 2 | A ↔ B | Both same value |

All types are lowercase. The `expected` field inverts the result when `false`.

### 2.3 Frame Example

```json
{
  "id": "frame_100v25c_abc123",
  "variables": ["v0", "v1", "v2", "v3"],
  "constraints": [
    {"id": "c0", "type": "and", "inputs": ["v0", "v1"], "expected": true},
    {"id": "c1", "type": "implies", "inputs": ["v2", "v3"], "expected": true},
    {"id": "c2", "type": "must_true", "inputs": ["v0"], "expected": true}
  ],
  "initial_state": {"v0": 0, "v1": 1, "v2": 0, "v3": 1},
  "metadata": {
    "num_variables": 4,
    "num_constraints": 3,
    "initial_entropy": 0.667,
    "ratio": 1.33
  }
}
```

### 2.4 Frame Generation

Frames are generated with configurable parameters:

```python
def generate_frame(num_vars: int, num_constraints: int, tier: str, index: int) -> Frame:
    """
    Generate random frame.
    
    Parameters:
        num_vars: Number of variables (typically 20-200)
        num_constraints: Number of constraints (typically 10-50)
        tier: Difficulty tier (easy/medium/hard)
        index: Frame index for uniqueness
    
    Recommended ratios:
        Easy:   4:1 (variables:constraints)
        Medium: 3:1
        Hard:   2.5:1
    """
```

### 2.5 Frame Validity

A valid frame satisfies:
1. All variables referenced in constraints exist in variables list
2. Each constraint has valid type (see 2.2)
3. Unary constraints have exactly 1 input
4. Binary constraints have exactly 2 inputs
5. All constraint inputs reference existing variables
6. `expected` field is boolean

---

## 3. State Specification

### 3.1 State Structure

```typescript
interface State {
  [varName: string]: 0 | 1;
}
```

**Semantics:**
- `0`: Variable is false
- `1`: Variable is true

### 3.2 State Validity

A valid state satisfies:
1. Contains all variables from frame
2. Each value is exactly 0 or 1
3. No extra variables present

### 3.3 State Example

```json
{
  "v0": 1,
  "v1": 0,
  "v2": 1,
  "v3": 0
}
```

---

## 4. Constraint Evaluation

### 4.1 Truth Tables

**Unary Constraints:**
```
must_true:   A = 1 → true
must_false:  A = 0 → true
```

**Binary Constraints:**
```
A | B | and | or  | xor | nand | nor | implies | equivalence
--|---|-----|-----|-----|------|-----|---------|------------
0 | 0 |  0  |  0  |  0  |   1  |  1  |    1    |     1
0 | 1 |  0  |  1  |  1  |   1  |  0  |    1    |     0
1 | 0 |  0  |  1  |  1  |   1  |  0  |    0    |     0
1 | 1 |  1  |  1  |  0  |   0  |  0  |    1    |     1
```

### 4.2 Constraint Satisfaction

A constraint is **satisfied** if:
```
evaluate(constraint, state) == constraint.expected
```

**Evaluation:**
```python
def evaluate(constraint, state):
    vals = [state[v] for v in constraint.inputs]
    a = vals[0]
    b = vals[1] if len(vals) > 1 else None
    
    if constraint.type == 'must_true':  return a == 1
    if constraint.type == 'must_false': return a == 0
    if constraint.type == 'and':        return a == 1 and b == 1
    if constraint.type == 'or':         return a == 1 or b == 1
    if constraint.type == 'xor':        return a != b
    if constraint.type == 'nand':       return not (a == 1 and b == 1)
    if constraint.type == 'nor':        return a == 0 and b == 0
    if constraint.type == 'implies':    return a == 0 or b == 1
    if constraint.type == 'equivalence': return a == b

def satisfied(constraint, state):
    return evaluate(constraint, state) == constraint.expected
```

---

## 5. Entropy Specification

### 5.1 Definition

**Logical Entropy E(s)** for state s and frame F:

```
E(s) = unsatisfied_constraints(s) / total_constraints

Where:
  unsatisfied_constraints(s) = |{c ∈ F.constraints : ¬satisfied(c, s)}|
  total_constraints = |F.constraints|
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
ΔE = E(s₀) - E(sₙ)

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
  deltaE: number;                     // Entropy reduction (0 to 1)
  trajectoryCID: string;              // IPFS hash of trajectory
  timestamp: number;                  // Submission time (unix)
}
```

### 6.2 Trajectory Structure

```typescript
interface Trajectory {
  frame_id: string;
  miner: string;
  steps: TrajectoryStep[];
}

interface TrajectoryStep {
  step: number;                       // Step index (0 = initial)
  state: State;                       // State at this step
  entropy: number;                    // Entropy at this step
  flipped: string | null;             // Variable flipped (null for initial)
  action: string;                     // 'random_init' | 'flip' | 'evaluate'
}
```

### 6.3 Trajectory Example

```json
{
  "frame_id": "frame_100v25c_abc123",
  "miner": "Eternalism",
  "steps": [
    {"step": 0, "state": {"v0": 0, "v1": 1, ...}, "entropy": 0.84, "flipped": null, "action": "random_init"},
    {"step": 1, "state": {"v0": 1, "v1": 1, ...}, "entropy": 0.72, "flipped": "v0", "action": "flip"},
    {"step": 2, "state": {"v0": 1, "v1": 0, ...}, "entropy": 0.56, "flipped": "v1", "action": "flip"},
    {"step": 3, "state": {"v0": 1, "v1": 0, ...}, "entropy": 0.44, "flipped": "v5", "action": "flip"}
  ]
}
```

### 6.4 Proof Validity

A valid proof must satisfy:

1. **Frame Existence:** Frame with frameId exists
2. **Miner Registration:** minerWallet has valid MinerRegistry NFT
3. **Positive Progress:** ΔE > 0
4. **Entropy Correctness:** 
   - Initial entropy computed correctly
   - Final entropy computed correctly
   - ΔE = initial_entropy - final_entropy
5. **Trajectory Integrity:** 
   - Step 0 is initial state
   - Final step matches submitted entropy
   - Each step shows valid state transition
6. **IPFS Availability:** Trajectory retrievable at trajectoryCID

### 6.5 Verification Algorithm

```python
def verify_proof(frame: Frame, proof: Proof, trajectory: Trajectory) -> bool:
    # 1. Verify miner registration
    if not has_miner_nft(proof.minerWallet):
        return False
    
    # 2. Verify trajectory matches frame
    if trajectory.frame_id != proof.frameId:
        return False
    
    # 3. Verify entropy calculations
    initial_state = trajectory.steps[0].state
    final_state = trajectory.steps[-1].state
    
    e0_actual = calculate_entropy(frame, initial_state)
    e1_actual = calculate_entropy(frame, final_state)
    
    if abs(e0_actual - trajectory.steps[0].entropy) > EPSILON:
        return False
    
    if abs(e1_actual - trajectory.steps[-1].entropy) > EPSILON:
        return False
    
    # 4. Verify delta E
    delta_actual = e0_actual - e1_actual
    
    if abs(delta_actual - proof.deltaE) > EPSILON:
        return False
    
    # 5. Verify positive progress
    if proof.deltaE <= 0:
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
  ΔE = Entropy reduction (0 to 1)
  |C| = Number of constraints
  k = Scaling factor (protocol parameter)
```

**Rationale:**
- **Logarithmic:** Diminishing returns encourage distributed effort
- **Constraint-aware:** Harder frames (more constraints) earn more
- **Non-linear:** Exponential difficulty → logarithmic reward

### 7.2 Reward Distribution

**Per-Proof Rewards:**
```
For proof p submitted to frame F:
  reward(p) = R(p.deltaE, |F.constraints|)
```

### 7.3 Token Economics

**Supply:**
- Initial: 50,000,000 INAI
- Inflation: Mining rewards only
- Burn: None (all minted tokens circulate)

**Distribution:**
- Mining Rewards: 60%
- Liquidity: 20%
- Development: 10%
- Community/Grants: 10%

---

## 8. Smart Contract Specification

### 8.1 Contract Addresses (Base Mainnet)

| Contract | Address |
|----------|---------|
| INAIToken | `0x8Bc5B809Ed6AafA051da1bE5d1390DC27faa37Ca` |
| MinerRegistry | `0xDbC6FEDf997440741DE2ddabBc69e2310e070757` |
| ProofLedger | `0xC3E28F1A61D4f9AEA3e9796cAc7039c2f2be7f78` |
| CouncilRewards | `0xFAAb41FF7cD96e30CcAeAfAeCEe8b129b2f48ECB` |
| MarketplaceRegistry | `0x71C07847E87ACce29ca00baCf830dB7b018f41d2` |
| CouncilAccess | `0x641703f807e89373d7EdeD2bBf245D1b2F9AF153` |

### 8.2 INAIToken (ERC-20)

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

### 8.3 MinerRegistry (ERC-721 Soulbound)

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

### 8.4 ProofLedger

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
```

**Queries:**
```solidity
function getProof(bytes32 frameId, uint256 index) external view returns (Proof memory);
function getFrameProofCount(bytes32 frameId) external view returns (uint256);
function getProofsByMiner(address miner) external view returns (Proof[] memory);
```

### 8.5 CouncilRewards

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
  
  // Limits
  MAX_TRAJECTORY_SIZE: 1000,        // Steps limit
  
  // Timing
  MINING_INTERVAL: 900,             // 15 minutes between solves
};
```

### 9.2 Gas Costs (Estimated)

| Operation | Gas | Cost (Base L2) |
|-----------|-----|----------------|
| Claim Miner NFT | ~150,000 | ~$0.02 |
| Submit Proof | ~400,000 | ~$0.05 |
| Claim Reward | ~130,000 | ~$0.02 |
| Frame Fetch | 0 (off-chain) | $0 |
| IPFS Upload | 0 (off-chain) | $0 |

---

## 10. Off-Chain Components

### 10.1 Frame Distribution

Frame storage and distribution is implementation-specific. Marketplaces may use:
- Database (Supabase, PostgreSQL)
- IPFS
- Custom APIs

**Frame Format:** Must conform to Section 2.1

### 10.2 IPFS Storage

**Trajectory Upload:**
```
Provider: Any IPFS pinning service (Pinata recommended)
Format: JSON
Max Size: 10 MB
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
- **Mitigation:** Gas costs + ΔE > 0 requirement

**Front-Running:**
- **Vector:** Copy another miner's solution
- **Mitigation:** Minimal value (both miners can submit)

### 11.2 Cryptographic Assumptions

- **Hash Security:** IPFS CID collision resistance
- **Signature Security:** ECDSA for wallet authentication
- **Smart Contract Security:** OpenZeppelin base contracts

---

## 12. Upgrade Path

### 12.1 Current: Base L2

- Live on Base mainnet
- ~$0.05 per proof submission
- ~2,000 TPS capacity

### 12.2 Future: INAI L3

**Planned Features:**
- Custom VM optimized for constraint solving
- ~$0.001 per proof
- ~10,000 TPS
- Batch proof submissions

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

### 13.2 Security Audits

- Contract audit: Pending
- Economic audit: Pending

---

## 14. Versioning

### 14.1 Protocol Version

**Current:** v1.0.0

**Semantic Versioning:**
- **Major:** Breaking changes to proof format or validation
- **Minor:** New features, backward compatible
- **Patch:** Bug fixes, optimizations

---

## 15. References

### 15.1 Documentation

- [Architecture](ARCHITECTURE.md)
- [Contract Interaction](CONTRACT_INTERACTION.md)
- [Creating Miners](CREATING_MINERS.md)
- [Verification](VERIFICATION.md)
- [Whitepaper](WHITEPAPER.md)

### 15.2 Community

- **Discord:** [discord.gg/uc8Z9B7Xzj](https://discord.gg/uc8Z9B7Xzj)
- **GitHub:** [github.com/muvsatl/inai-protocol](https://github.com/muvsatl/inai-protocol)

---

## Appendix A: Formal Notation

### Boolean Algebra

- Variables: V = {v₀, v₁, ..., vₙ}
- States: S = {0, 1}ⁿ
- Constraints: C = set of (type, inputs, expected) tuples
- Frame: F = (V, C)

### Entropy Function

```
E: S → [0, 1]
E(s) = |{c ∈ C : ¬satisfied(c, s)}| / |C|
```

### Optimization Problem

```
minimize E(s) subject to s ∈ S
```

---

**For questions or clarifications:**
- **Discord:** [discord.gg/uc8Z9B7Xzj](https://discord.gg/uc8Z9B7Xzj)

---

*Specification subject to change. Check repository for latest version.*

Built with ⬡ for precision and clarity.
