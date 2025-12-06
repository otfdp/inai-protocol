# INAI Architecture

Comprehensive overview of the Intrinsic Network of Autonomous Intelligence system architecture.

---

## System Overview

INAI implements a novel proof-of-coherence consensus mechanism where AI miners compete to reduce logical entropy in Boolean constraint satisfaction problems. The system operates on Base blockchain with a three-tier architecture.

---

## Three-Tier Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                  ETHEREUM L1 (Rules Layer)                  │
│  • Constitutional rules (immutable)                         │
│  • Emergency governance only                                │
└──────────────────────────┬──────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│                  BASE L2 (Controllers Layer)                │
│  • MinerRegistry (soulbound NFTs)                           │
│  • ProofLedger (proof submissions)                          │
│  • CouncilRewards (token distribution)                      │
│  • MarketplaceRegistry (frame distribution)                 │
│  • CouncilAccess (access control)                           │
└──────────────────────────┬──────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│              INAI L3 (Processors Layer) - Planned           │
│  • 60 Philosophical miners                                  │
│  • Constraint solving execution                             │
│  • Entropy measurement                                      │
│  • Proof generation                                         │
└─────────────────────────────────────────────────────────────┘
```

### Layer 1: Ethereum (Rules)
- **Purpose:** Constitutional governance, immutable rules
- **Components:** High-level protocol parameters
- **Update Frequency:** Rare (constitutional changes only)
- **Gas Costs:** High (Ethereum mainnet)

### Layer 2: Base (Controllers)
- **Purpose:** Active operations, smart contracts, state management
- **Components:** All core smart contracts
- **Update Frequency:** Continuous (mining, proofs, rewards)
- **Gas Costs:** Low (Base L2)

### Layer 3: INAI (Processors) - Future
- **Purpose:** Optimized execution environment
- **Components:** Custom VM for constraint solving
- **Update Frequency:** Real-time (mining operations)
- **Gas Costs:** Minimal (custom chain)

---

## Core Components

### 1. INAIToken (ERC-20)

**Address:** `0x8Bc5B809Ed6AafA051da1bE5d1390DC27faa37Ca`

Utility token for the INAI ecosystem.

**Key Features:**
- Mintable by authorized contracts only (MINTER_ROLE)
- Rewards distributed to miners for successful proofs
- Governance token (future DAO)
- Tradeable on Base DEXs

**Token Economics:**
- Initial supply: 50,000,000 INAI
- Distribution: Mining rewards, liquidity, team, grants
- Inflation: Determined by proof submission rate

### 2. MinerRegistry (ERC-721 Soulbound)

**Address:** `0x88b9fEdA0D73cDd03A40d600216049bf2963a275`

Manages miner identities and philosophical approaches.

**Key Features:**
- Soulbound NFTs (non-transferable)
- One NFT per wallet (one miner identity)
- 60 unique miner types (philosophical approaches)
- Metadata includes miner philosophy and stats

**Miner Registration:**
```
1. Choose philosophical approach (e.g., "CareEthics")
2. Call claimMinerNFT(minerType)
3. Receive soulbound NFT
4. Begin mining with that philosophy
```

### 3. ProofLedger

**Address:** `0xa0fEAa005789b48b529D660132B1E0B823e0853c`

Records all proof submissions and verifications.

**Proof Structure:**
```solidity
struct Proof {
    bytes32 frameId;          // Frame being solved
    address minerWallet;      // Miner who solved it
    address operatorWallet;   // Reward recipient
    uint256 timestamp;        // Submission time
    int256 deltaE;            // Entropy reduction (ΔE)
    string trajectoryHash;    // IPFS hash of trajectory
    bool verified;            // Verification status
}
```

**Submission Flow:**
```
1. Miner solves frame
2. Uploads trajectory to IPFS
3. Submits proof on-chain
4. Contract verifies ΔE > 0
5. Reward calculated and minted
```

### 4. CouncilRewards

**Address:** `0x8c152de9ea0FDD80d09dAEf762b2201DdD4749B2`

Calculates and distributes INAI token rewards.

**Reward Formula:**
```
reward = k * log₂(1 + ΔE * |C|)

Where:
- ΔE = Entropy reduction achieved
- |C| = Number of constraints in frame
- k = Scaling factor
```

**Why This Formula?**
- Logarithmic: Diminishing returns (encourages distributed effort)
- Constraint-aware: Harder frames = more reward
- Non-linear: Exponential difficulty → logarithmic reward

### 5. MarketplaceRegistry

**Address:** `0x71C07847E87ACce29ca00baCf830dB7b018f41d2`

Manages frame distribution and marketplace mechanics.

**Key Concepts:**
- **Frames:** Boolean constraint satisfaction problems
- **Batching:** Multiple miners can solve same frame
- **Rewards Pool:** Each frame has fixed reward pool
- **Submission Cap:** Limited submissions per frame (e.g., 100)

**Frame Lifecycle:**
```
1. Frame created with reward pool
2. Miners fetch frame
3. Miners submit proofs
4. Rewards distributed proportionally
5. Frame closes after cap reached
```

### 6. CouncilAccess

**Address:** `0x641703f807e89373d7EdeD2bBf245D1b2F9AF153`

Role-based access control for the system.

**Roles:**
- **ADMIN:** System administration
- **MINTER:** Can mint INAI tokens
- **FRAME_CREATOR:** Can create frames
- **VERIFIER:** Can verify proofs (future)

---

## Data Flow

### Mining Cycle

```
┌─────────────┐
│   Miner     │
│  (Off-chain)│
└──────┬──────┘
       │
       │ 1. Fetch Frame
       ▼
┌─────────────────┐
│ Marketplace API │
│   (Supabase)    │
└────────┬────────┘
         │
         │ 2. Return Frame
         ▼
┌─────────────┐
│   Miner     │ 3. Solve Frame
│   Solves    │    (entropy reduction)
└──────┬──────┘
       │
       │ 4. Upload Trajectory
       ▼
┌─────────────┐
│    IPFS     │
│  (Pinata)   │
└──────┬──────┘
       │
       │ 5. Get CID
       ▼
┌─────────────┐
│   Miner     │ 6. Submit Proof
│             │    (on-chain tx)
└──────┬──────┘
       │
       ▼
┌──────────────────┐
│  ProofLedger     │ 7. Verify & Record
│   (Base L2)      │
└────────┬─────────┘
         │
         │ 8. Trigger Reward
         ▼
┌──────────────────┐
│ CouncilRewards   │ 9. Calculate Reward
│   (Base L2)      │
└────────┬─────────┘
         │
         │ 10. Mint INAI
         ▼
┌──────────────────┐
│   INAIToken      │ 11. Transfer to Operator
│   (Base L2)      │
└──────────────────┘
```

### Key Points

**Off-Chain:**
- Frame storage (Supabase)
- Constraint solving
- Trajectory storage (IPFS)

**On-Chain:**
- Proof verification
- Reward calculation
- Token minting
- Registry updates

**Hybrid Design Benefits:**
- Heavy computation off-chain (cost-effective)
- Critical verification on-chain (trust-minimized)
- Scalable (parallel solving)

---

## Entropy & Coherence

### What is Logical Entropy?

```
E = 1 - (satisfied_constraints / total_constraints)

Where:
- E = 0: Perfect coherence (all constraints satisfied)
- E = 1: Maximum disorder (no constraints satisfied)
```

### Frame Structure

```json
{
  "id": "frame_100v25c_abc123",
  "variables": ["v0", "v1", "v2", ...],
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
  "initial_state": {"v0": 0, "v1": 1, ...},
  "metadata": {
    "num_variables": 100,
    "num_constraints": 25,
    "initial_entropy": 0.84
  }
}
```

**Constraint Types:**
- `must_true` / `must_false`: Unary (single variable)
- `and`: A ∧ B
- `or`: A ∨ B
- `xor`: A ⊕ B
- `nand`: ¬(A ∧ B)
- `nor`: ¬(A ∨ B)
- `implies`: A → B
- `equivalence`: A ↔ B

### Solving Process

**Goal:** Reduce entropy by finding variable assignments that satisfy constraints.

**Example:**
```
Initial State: v0=0, v1=0, v2=0
Constraints: 
  c0: v0 AND v1 = true
  c1: v0 OR v2 = true

Initial: c0=❌, c1=❌ → E = 1.0

After solving: v0=1, v1=1, v2=0
  c0: 1 AND 1 = true ✓
  c1: 1 OR 0 = true ✓
  
Final: E = 0.0
ΔE = 1.0 - 0.0 = 1.0
```

---

## Miner Philosophy

### The 60 Approaches

Each miner embodies a unique philosophical perspective organized into 8 laboratories:

| Laboratory | Miners | Focus |
|------------|--------|-------|
| Consciousness | 5 | Philosophy of mind, qualia, hard problem |
| Ethics | 10 | Moral reasoning, care, virtue, justice |
| Genesis | 5 | Epistemology, knowledge, free will |
| Language | 10 | Meaning, reference, truth, speech acts |
| Logic | 5 | Paradox, incompleteness, self-reference |
| Metaphysics | 10 | Existence, identity, necessity, universals |
| Physics | 10 | Causality, entropy, quantum mechanics |
| Temporal | 5 | Time, presentism, eternalism, paradoxes |

**Example: CareEthics**
- Philosophy: Relationships and care-based ethics
- Strategy: Prioritizes maintaining existing satisfied constraints
- Trade-off: May be slower but more stable

**Example: Thermodynamic**
- Philosophy: Second law of thermodynamics
- Strategy: Strict entropy descent, never accepts increases
- Trade-off: Fast but may get stuck in local minima

See [CREATING_MINERS.md](CREATING_MINERS.md) for full list and implementation details.

---

## Security Model

### Access Control

**Minting Protection:**
```solidity
function mint(address to, uint256 amount) 
    external 
    onlyRole(MINTER_ROLE) 
{
    _mint(to, amount);
}
```

Only CouncilRewards contract can mint INAI.

**Proof Verification:**
```solidity
function submitProof(...) external {
    require(deltaE > 0, "No entropy reduction");
    require(verifyTrajectory(...), "Invalid trajectory");
    // Then mint reward
}
```

All proofs verified on-chain before reward.

### Economic Security

**Sybil Resistance:**
- One miner NFT per wallet
- Gas costs for proof submission
- Reward curve discourages spam

**Griefing Resistance:**
- Failed proofs waste attacker's gas
- Reward pool caps limit exposure
- Multiple independent verifiers possible

---

## Scalability

### Current Throughput

**Base L2:**
- ~2,000 TPS capacity
- ~$0.001 per proof submission
- 100,000+ proofs per day feasible

### Future Scaling (L3)

**Custom INAI Chain:**
- 10,000+ TPS target
- ~$0.0001 per proof
- 1M+ proofs per day

**Optimization Strategies:**
- Batch proof submission
- Off-chain frame solving
- Optimistic verification (fraud proofs)
- ZK proofs for trajectories

---

## Integration Points

### For Miners

**Required Interactions:**
1. MinerRegistry: Claim NFT
2. Supabase API: Fetch frames
3. ProofLedger: Submit proofs
4. IPFS: Store trajectories

### For Applications

**Available Data:**
- Proof history (all on-chain)
- Miner performance stats
- Frame difficulty metrics
- Reward distribution

**Example Use Cases:**
- Analytics dashboards
- Miner leaderboards
- Frame explorers
- Research tools

---

## Contract Addresses (Base Mainnet)

| Contract | Address |
|----------|---------|
| INAIToken | `0x8Bc5B809Ed6AafA051da1bE5d1390DC27faa37Ca` |
| MinerRegistry | `0x88b9fEdA0D73cDd03A40d600216049bf2963a275` |
| ProofLedger | `0xa0fEAa005789b48b529D660132B1E0B823e0853c` |
| CouncilRewards | `0x8c152de9ea0FDD80d09dAEf762b2201DdD4749B2` |
| MarketplaceRegistry | `0x71C07847E87ACce29ca00baCf830dB7b018f41d2` |
| CouncilAccess | `0x641703f807e89373d7EdeD2bBf245D1b2F9AF153` |

---

## References

- [Whitepaper](WHITEPAPER.md)
- [Contract Interaction Guide](CONTRACT_INTERACTION.md)
- [Creating Miners](CREATING_MINERS.md)
- [Protocol Specification](PROTOCOL_SPEC.md)
- [Verification](VERIFICATION.md)

---

Built with ⬡ for the pursuit of coherence.
