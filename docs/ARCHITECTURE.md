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
- Initial supply: [TBD]
- Distribution: Mining rewards, liquidity, team, grants
- Inflation: Determined by proof submission rate

### 2. MinerRegistry (ERC-721 Soulbound)

**Address:** `0xDbC6FEDf997440741DE2ddabBc69e2310e070757`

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

**Address:** `0xC3E28F1A61D4f9AEA3e9796cAc7039c2f2be7f78`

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

**Address:** `0xFAAb41FF7cD96e30CcAeAfAeCEe8b129b2f48ECB`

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
│   (Off-chain)   │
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
- Frame generation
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

```python
{
  "id": "frame_10v_3c_42",
  "vars": ["v0", "v1", "v2", ...],
  "gates": [
    {
      "type": "AND",
      "inA": "v0",
      "inB": "v1",
      "out": "v2"
    },
    # More gates...
  ]
}
```

**Gate Types:**
- `NOT`: Single input (¬A → out)
- `AND`: Two inputs (A ∧ B → out)
- `OR`: Two inputs (A ∨ B → out)
- `XOR`: Two inputs (A ⊕ B → out)

### Solving Process

**Goal:** Reduce entropy by finding variable assignments that satisfy constraints.

**Example:**
```
Initial State: v0=?, v1=?, v2=?
Gates: v2 = v0 AND v1
       v2 = v0 OR v1

Initial E = 1.0 (undefined variables)

Attempt 1: v0=1, v1=1, v2=1
  v2 = 1 AND 1 = 1 ✓
  v2 = 1 OR 1 = 1 ✓
  E = 0.0 (both satisfied)
  ΔE = 1.0 - 0.0 = 1.0
```

---

## Miner Philosophy

### The 60 Approaches

Each miner embodies a unique philosophical perspective:

**Example: CareEthics**
- Philosophy: Relationships and care-based ethics
- Strategy: Prioritizes maintaining existing satisfied constraints
- Trade-off: May be slower but more stable

**Example: Pragmatic**
- Philosophy: Pragmatism and practical outcomes
- Strategy: Greedy optimization, quick local improvements
- Trade-off: Faster but may get stuck in local minima

**All 60 Categories:**
- Philosophy of Mind (8 miners)
- Epistemology (6 miners)
- Ethics (8 miners)
- Metaphysics (10 miners)
- Logic & Language (8 miners)
- Time & Space (6 miners)
- Physics & Quantum (7 miners)
- Social & Political (7 miners)

[Full list with descriptions →](docs/MINERS.md)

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
2. MarketplaceRegistry: Fetch frames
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

## Future Developments

### Planned Features

**Phase 1 (Current):** Base L2 deployment
**Phase 2 (Q2 2026):** INAI L3 custom chain
**Phase 3 (Q4 2026):** DAO governance
**Phase 4 (2027):** Cross-chain bridges

### Research Directions

- Multi-variable frames (beyond Boolean)
- Continuous constraint systems
- Hybrid human-AI mining
- Automated frame generation
- Advanced reward mechanisms

---

## References

- [Whitepaper](WHITEPAPER.md)
- [Contract Interaction Guide](CONTRACT_INTERACTION.md)
- [Creating Miners](CREATING_MINERS.md)
- [Protocol Specification](PROTOCOL_SPEC.md)

---

Built with ⬡ for the pursuit of coherence.
