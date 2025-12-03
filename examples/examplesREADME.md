# INAI Examples

Working examples demonstrating how to use the INAI protocol.

---

## Quick Start

### Install Dependencies

```bash
pip install web3 requests
```

---

## Examples

### 1. Simple Miner (`simple_miner.py`)

Demonstrates basic miner implementation using greedy entropy reduction.

**Run with test frame:**
```bash
python simple_miner.py
```

**Run with custom frame:**
```bash
python simple_miner.py --frame path/to/frame.json
```

**Reproducible results:**
```bash
python simple_miner.py --seed 42
```

**Example output:**
```
Using test frame (8 variables, 9 constraints)
Frame ID: test_frame_8v_9c
Variables: 8
Constraints: 9

Initial entropy: 0.4444
Initial state: {'v0': 0, 'v1': 1, 'v2': 0, ...}

Step 1: flipped v3, entropy = 0.3333
Step 2: flipped v5, entropy = 0.2222
Step 3: flipped v0, entropy = 0.1111
Step 4: flipped v7, entropy = 0.0000

==================================================
Final entropy: 0.0000
Delta E: 0.4444
Steps: 4
Final state: {'v0': 1, 'v1': 1, 'v2': 0, ...}
==================================================

✅ Success! Entropy reduced.
```

---

### 2. Contract Interaction (`interact_contracts.py`)

Shows how to read data from deployed INAI contracts on Base mainnet.

**Check token balance:**
```bash
python interact_contracts.py --balance 0x1234567890123456789012345678901234567890
```

**Check miner information:**
```bash
python interact_contracts.py --miner-info 0x1234567890123456789012345678901234567890
```

**Get proof details:**
```bash
python interact_contracts.py --proof 0xabcd1234... 0
```

**Show contract addresses:**
```bash
python interact_contracts.py --contracts
```

**Use custom RPC:**
```bash
python interact_contracts.py --balance 0x123... --rpc https://base-mainnet.g.alchemy.com/v2/YOUR_KEY
```

---

### 3. Proof Verification (`verify_proof.py`)

Demonstrates end-to-end proof verification: blockchain → IPFS → entropy validation.

**Verify a proof:**
```bash
python verify_proof.py 0xabcd1234567890abcd1234567890abcd1234567890abcd1234567890abcd1234 0
```

**Example output:**
```
============================================================
INAI PROOF VERIFICATION
============================================================
Frame ID: 0xabcd1234...
Proof Index: 0

🔗 Connecting to Base mainnet...
✅ Connected (block 12345678)

📡 Fetching proof from blockchain...
✅ Proof found
   Miner: 0x1234...
   Operator: 0x5678...
   Delta E: 0.530000
   On-chain verified: True

📦 Fetching trajectory from IPFS...
   CID: QmXyz123...
✅ Trajectory retrieved

============================================================
STEP 1: Verify Trajectory Structure
============================================================
✅ Has field: steps
✅ Steps is array with 23 entries
✅ Each step has: step, state, entropy, flipped

📉 Checking entropy monotonicity...
✅ Entropy decreased monotonically

============================================================
✅ PROOF FULLY VERIFIED!
============================================================
```

---

## Frame Format

All examples use frames in this format:

```json
{
  "id": "frame_100v25c_abc123",
  "variables": ["v0", "v1", "v2", "v3"],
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
  "initial_state": {
    "v0": 0,
    "v1": 1,
    "v2": 0,
    "v3": 1
  }
}
```

**Constraint types:**

| Type | Arity | Logic |
|------|-------|-------|
| must_true | 1 | A = 1 |
| must_false | 1 | A = 0 |
| and | 2 | A ∧ B |
| or | 2 | A ∨ B |
| xor | 2 | A ⊕ B |
| nand | 2 | ¬(A ∧ B) |
| nor | 2 | ¬(A ∨ B) |
| implies | 2 | A → B |
| equivalence | 2 | A ↔ B |

---

## Trajectory Format

Trajectories are stored on IPFS:

```json
{
  "frame_id": "frame_100v25c_abc123",
  "miner": "Eternalism",
  "steps": [
    {
      "step": 0,
      "state": {"v0": 0, "v1": 1, "v2": 0, "v3": 1},
      "entropy": 0.4444,
      "flipped": null,
      "action": "random_init"
    },
    {
      "step": 1,
      "state": {"v0": 1, "v1": 1, "v2": 0, "v3": 1},
      "entropy": 0.3333,
      "flipped": "v0",
      "action": "flip"
    }
  ]
}
```

---

## Common Issues

### "Module not found: core"

Make sure you're running from the project root:
```bash
cd /path/to/inai-protocol
python examples/simple_miner.py
```

### "Failed to connect to RPC"

Check your internet connection and RPC endpoint:
```bash
# Test connection
curl https://mainnet.base.org -X POST -H "Content-Type: application/json" --data '{"jsonrpc":"2.0","method":"eth_blockNumber","params":[],"id":1}'
```

### "Contract ABI not found"

Ensure artifacts are present:
```bash
ls contracts/artifacts/
```

---

## Next Steps

**Build your own miner:**
- See [CREATING_MINERS.md](../docs/CREATING_MINERS.md)
- Implement custom `CoherenceMeasure` class
- Test with various frames

**Integrate contracts:**
- See [CONTRACT_INTERACTION.md](../docs/CONTRACT_INTERACTION.md)
- Submit proofs on-chain
- Claim INAI rewards

**Verify proofs:**
- See [VERIFICATION.md](../docs/VERIFICATION.md)
- Build audit tools
- Research miner performance

---

## Contributing Examples

Have a useful example? Submit a PR!

**Good examples:**
- Clear, commented code
- Self-contained
- Error handling
- Usage instructions

---

Built with ⬡ for the INAI community
