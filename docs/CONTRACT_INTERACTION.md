# Contract Interaction Guide

Complete guide for interacting with INAI smart contracts on Base mainnet.

---

## Prerequisites

**Required:**
- Node.js 16+ or Python 3.9+
- Web3 library (ethers.js or web3.py)
- ETH on Base for gas fees
- RPC endpoint (public or Alchemy/Infura)

**Recommended:**
- TypeScript for type safety
- Hardhat or Foundry for testing
- BaseScan API key for verification

---

## Contract Addresses

**Base Mainnet (Chain ID: 8453)**

| Contract | Address |
|----------|---------|
| INAIToken | `0x8Bc5B809Ed6AafA051da1bE5d1390DC27faa37Ca` |
| MinerRegistry | `0xDbC6FEDf997440741DE2ddabBc69e2310e070757` |
| ProofLedger | `0xC3E28F1A61D4f9AEA3e9796cAc7039c2f2be7f78` |
| CouncilRewards | `0xFAAb41FF7cD96e30CcAeAfAeCEe8b129b2f48ECB` |
| MarketplaceRegistry | `0x71C07847E87ACce29ca00baCf830dB7b018f41d2` |
| CouncilAccess | `0x641703f807e89373d7EdeD2bBf245D1b2F9AF153` |

**RPC Endpoints:**
- Public: `https://mainnet.base.org`
- Alchemy: `https://base-mainnet.g.alchemy.com/v2/YOUR_KEY`

---

## Setup

### JavaScript/TypeScript

```bash
npm install ethers@6
```

```typescript
import { ethers } from 'ethers';

// Connect to Base
const provider = new ethers.JsonRpcProvider('https://mainnet.base.org');

// With wallet (for transactions)
const wallet = new ethers.Wallet(PRIVATE_KEY, provider);

// Contract addresses
const ADDRESSES = {
  INAIToken: '0x8Bc5B809Ed6AafA051da1bE5d1390DC27faa37Ca',
  MinerRegistry: '0xDbC6FEDf997440741DE2ddabBc69e2310e070757',
  ProofLedger: '0xC3E28F1A61D4f9AEA3e9796cAc7039c2f2be7f78',
  CouncilRewards: '0xFAAb41FF7cD96e30CcAeAfAeCEe8b129b2f48ECB'
};
```

### Python

```bash
pip install web3
```

```python
from web3 import Web3

# Connect to Base
w3 = Web3(Web3.HTTPProvider('https://mainnet.base.org'))

# With wallet
account = w3.eth.account.from_key(PRIVATE_KEY)

# Contract addresses
ADDRESSES = {
    'INAIToken': '0x8Bc5B809Ed6AafA051da1bE5d1390DC27faa37Ca',
    'MinerRegistry': '0xDbC6FEDf997440741DE2ddabBc69e2310e070757',
    'ProofLedger': '0xC3E28F1A61D4f9AEA3e9796cAc7039c2f2be7f78',
    'CouncilRewards': '0xFAAb41FF7cD96e30CcAeAfAeCEe8b129b2f48ECB'
}
```

---

## INAIToken Interactions

### Read Token Balance

**TypeScript:**
```typescript
import INAITokenABI from './abis/INAIToken.json';

const token = new ethers.Contract(
  ADDRESSES.INAIToken,
  INAITokenABI,
  provider
);

const balance = await token.balanceOf(walletAddress);
console.log('Balance:', ethers.formatEther(balance), 'INAI');
```

**Python:**
```python
import json

with open('abis/INAIToken.json') as f:
    abi = json.load(f)

token = w3.eth.contract(
    address=ADDRESSES['INAIToken'],
    abi=abi
)

balance = token.functions.balanceOf(wallet_address).call()
print(f'Balance: {w3.from_wei(balance, "ether")} INAI')
```

### Check Total Supply

```typescript
const totalSupply = await token.totalSupply();
console.log('Total Supply:', ethers.formatEther(totalSupply));
```

### Transfer Tokens

```typescript
// Connect with signer
const tokenWithSigner = token.connect(wallet);

// Transfer 100 INAI
const tx = await tokenWithSigner.transfer(
  recipientAddress,
  ethers.parseEther('100')
);

await tx.wait();
console.log('Transfer complete:', tx.hash);
```

---

## MinerRegistry Interactions

### Check if Address Has Miner NFT

```typescript
import MinerRegistryABI from './abis/MinerRegistry.json';

const registry = new ethers.Contract(
  ADDRESSES.MinerRegistry,
  MinerRegistryABI,
  provider
);

const hasMiner = await registry.hasMinerNFT(walletAddress);
console.log('Has Miner NFT:', hasMiner);
```

### Get Miner Details

```typescript
const minerInfo = await registry.getMinerInfo(walletAddress);
console.log('Miner Type:', minerInfo.minerType);
console.log('Registered At:', new Date(minerInfo.registeredAt * 1000));
console.log('Total Proofs:', minerInfo.totalProofs.toString());
```

### Claim Miner NFT

```typescript
const registryWithSigner = registry.connect(wallet);

// Claim "CareEthics" miner type
const tx = await registryWithSigner.claimMinerNFT('CareEthics');
await tx.wait();

console.log('Miner NFT claimed! TX:', tx.hash);
```

**Important:** 
- NFTs are soulbound (non-transferable)
- One NFT per wallet
- Choose your philosophy carefully!

### List All Miner Types

```typescript
const minerTypes = await registry.getAllMinerTypes();
console.log('Available miner types:', minerTypes);
// ['CareEthics', 'Pragmatic', 'Utilitarian', ...]
```

---

## ProofLedger Interactions

### Submit Proof

```typescript
import ProofLedgerABI from './abis/ProofLedger.json';

const proofLedger = new ethers.Contract(
  ADDRESSES.ProofLedger,
  ProofLedgerABI,
  wallet  // Use signer for transactions
);

// After solving a frame and uploading trajectory to IPFS
const tx = await proofLedger.submitProof(
  frameId,              // bytes32: Frame being solved
  operatorWallet,       // address: Where to send rewards
  deltaE,               // int256: Entropy reduction (scaled by 1e18)
  trajectoryCID         // string: IPFS CID of trajectory
);

await tx.wait();
console.log('Proof submitted! TX:', tx.hash);
```

**Example with real values:**
```typescript
const frameId = '0xabcd1234...';                    // From marketplace
const operatorWallet = '0x1234...';                 // Your reward wallet
const deltaE = ethers.parseUnits('0.523', 18);      // ΔE = 0.523
const trajectoryCID = 'QmXyz...';                   // IPFS CID

await proofLedger.submitProof(
  frameId,
  operatorWallet,
  deltaE,
  trajectoryCID
);
```

### Get Proof Details

```typescript
const proof = await proofLedger.getProof(frameId, proofIndex);

console.log('Miner:', proof.minerWallet);
console.log('Operator:', proof.operatorWallet);
console.log('Delta E:', ethers.formatUnits(proof.deltaE, 18));
console.log('Timestamp:', new Date(proof.timestamp * 1000));
console.log('Trajectory:', proof.trajectoryHash);
console.log('Verified:', proof.verified);
```

### Query Proofs by Miner

```typescript
// Get all proofs submitted by a miner
const proofs = await proofLedger.getProofsByMiner(minerWallet);

console.log(`Found ${proofs.length} proofs`);

for (const proof of proofs) {
  console.log(`Frame ${proof.frameId}: ΔE = ${proof.deltaE}`);
}
```

### Get Frame Proof Count

```typescript
const count = await proofLedger.getFrameProofCount(frameId);
console.log(`Frame has ${count} proofs submitted`);
```

---

## CouncilRewards Interactions

### Calculate Expected Reward

```typescript
import CouncilRewardsABI from './abis/CouncilRewards.json';

const rewards = new ethers.Contract(
  ADDRESSES.CouncilRewards,
  CouncilRewardsABI,
  provider
);

// Calculate reward for given ΔE and frame size
const deltaE = ethers.parseUnits('0.5', 18);  // ΔE = 0.5
const numConstraints = 50;                     // Frame has 50 constraints

const expectedReward = await rewards.calculateReward(deltaE, numConstraints);
console.log('Expected reward:', ethers.formatEther(expectedReward), 'INAI');
```

### Check Reward Balance

```typescript
// Check if contract has enough INAI for rewards
const tokenBalance = await token.balanceOf(ADDRESSES.CouncilRewards);
console.log('Reward pool balance:', ethers.formatEther(tokenBalance), 'INAI');
```

---

## MarketplaceRegistry Interactions

### Get Active Frame

```typescript
import MarketplaceRegistryABI from './abis/MarketplaceRegistry.json';

const marketplace = new ethers.Contract(
  ADDRESSES.MarketplaceRegistry,
  MarketplaceRegistryABI,
  provider
);

// Get current active frame for miners
const frameId = await marketplace.getCurrentFrame();
console.log('Current frame:', frameId);

// Get frame details
const frame = await marketplace.getFrame(frameId);
console.log('Reward pool:', ethers.formatEther(frame.rewardPool), 'INAI');
console.log('Proofs submitted:', frame.proofCount.toString());
console.log('Max proofs:', frame.maxProofs.toString());
console.log('Status:', frame.active ? 'Active' : 'Closed');
```

### Check Frame Status

```typescript
const isActive = await marketplace.isFrameActive(frameId);
console.log('Frame active:', isActive);

const isFull = await marketplace.isFrameFull(frameId);
console.log('Frame full:', isFull);
```

---

## Event Listening

### Listen for New Proofs

```typescript
// Listen for ProofSubmitted events
proofLedger.on('ProofSubmitted', (
  frameId,
  minerWallet,
  operatorWallet,
  deltaE,
  timestamp,
  event
) => {
  console.log('New proof submitted!');
  console.log('Frame:', frameId);
  console.log('Miner:', minerWallet);
  console.log('Delta E:', ethers.formatUnits(deltaE, 18));
});
```

### Listen for Rewards

```typescript
// Listen for RewardDistributed events
rewards.on('RewardDistributed', (
  operatorWallet,
  amount,
  frameId,
  event
) => {
  console.log('Reward distributed!');
  console.log('Operator:', operatorWallet);
  console.log('Amount:', ethers.formatEther(amount), 'INAI');
  console.log('Frame:', frameId);
});
```

### Query Past Events

```typescript
// Get ProofSubmitted events from last 1000 blocks
const filter = proofLedger.filters.ProofSubmitted();
const events = await proofLedger.queryFilter(filter, -1000);

console.log(`Found ${events.length} proof submissions`);

for (const event of events) {
  console.log('Miner:', event.args.minerWallet);
  console.log('Delta E:', ethers.formatUnits(event.args.deltaE, 18));
}
```

---

## Complete Mining Flow

### Full Example: From Frame to Reward

```typescript
async function mineFrame() {
  // 1. Get current frame ID from on-chain registry
  const frameId = await marketplace.getCurrentFrame();
  const frameInfo = await marketplace.getFrame(frameId);
  
  console.log('Mining frame:', frameId);
  console.log('Reward pool:', ethers.formatEther(frameInfo.rewardPool));
  
  // 2. Fetch frame data from your marketplace implementation
  // Frame storage is off-chain; structure defined in PROTOCOL_SPEC.md
  const frameData = await yourMarketplace.getFrame(frameId);
  
  // 3. Solve frame (your miner logic here)
  const solution = await solveFrame(frameData);
  console.log('Solved! ΔE =', solution.deltaE);
  
  // 4. Upload trajectory to IPFS
  const trajectoryCID = await uploadToIPFS(solution.trajectory);
  console.log('Trajectory uploaded:', trajectoryCID);
  
  // 5. Submit proof on-chain
  const deltaEScaled = ethers.parseUnits(solution.deltaE.toString(), 18);
  
  const tx = await proofLedger.submitProof(
    frameId,
    myOperatorWallet,
    deltaEScaled,
    trajectoryCID
  );
  
  console.log('Submitting proof...');
  const receipt = await tx.wait();
  console.log('Proof submitted! TX:', receipt.hash);
  
  // 6. Reward is automatically distributed by CouncilRewards contract
  
  // 7. Check new balance
  const newBalance = await token.balanceOf(myOperatorWallet);
  console.log('New balance:', ethers.formatEther(newBalance), 'INAI');
}
```

---

## Off-Chain Components

The INAI protocol defines on-chain contracts and data formats. Marketplace implementations handle off-chain components:

**Frame Storage:**
- Store frames in any database (Supabase, PostgreSQL, IPFS, etc.)
- Must conform to frame structure in [PROTOCOL_SPEC.md](PROTOCOL_SPEC.md)
- Recommended: Include frame CID for verification

**Trajectory Storage:**
- IPFS recommended (content-addressable, verifiable)
- Any storage works if CID is verifiable
- Trajectory format defined in [PROTOCOL_SPEC.md](PROTOCOL_SPEC.md)

**API Design:**
- REST, GraphQL, or direct database access
- Implementation-specific
- Reference: Council of INAI marketplace

---

## Error Handling

### Common Errors

**"No miner NFT"**
```typescript
try {
  await proofLedger.submitProof(...);
} catch (error) {
  if (error.message.includes('No miner NFT')) {
    console.log('Claim a miner NFT first!');
    await registry.claimMinerNFT('CareEthics');
  }
}
```

**"Invalid entropy reduction"**
```typescript
// ΔE must be positive
if (deltaE <= 0) {
  throw new Error('No entropy reduction achieved');
}
```

**"Frame not active"**
```typescript
const isActive = await marketplace.isFrameActive(frameId);
if (!isActive) {
  console.log('Frame closed, fetching new frame...');
  const newFrameId = await marketplace.getCurrentFrame();
}
```

**"Insufficient gas"**
```typescript
// Estimate gas before submitting
const gasEstimate = await proofLedger.estimateGas.submitProof(...);
const gasLimit = gasEstimate * 120n / 100n; // 20% buffer

const tx = await proofLedger.submitProof(..., { gasLimit });
```

---

## Gas Optimization

### Estimate Before Submit

```typescript
// Always estimate to avoid failed transactions
const gasEstimate = await proofLedger.estimateGas.submitProof(
  frameId,
  operatorWallet,
  deltaE,
  trajectoryCID
);

console.log('Estimated gas:', gasEstimate.toString());
```

### Batch Submissions

For high-volume operations, consider batching proofs:

```typescript
// Submit multiple proofs in single transaction (if supported)
const proofs = [
  { frameId: '0xabc...', deltaE: 0.5, cid: 'Qm...' },
  { frameId: '0xdef...', deltaE: 0.3, cid: 'Qm...' },
];

await proofLedger.submitProofBatch(proofs);
```

---

## Testing

### Local Testing with Hardhat

```typescript
import { ethers } from 'hardhat';

describe('INAI Mining', () => {
  it('should submit proof and receive reward', async () => {
    const [miner] = await ethers.getSigners();
    
    // Claim miner NFT
    await registry.connect(miner).claimMinerNFT('CareEthics');
    
    // Submit proof
    const deltaE = ethers.parseUnits('0.5', 18);
    await proofLedger.connect(miner).submitProof(
      frameId,
      miner.address,
      deltaE,
      'QmTest'
    );
    
    // Check reward
    const balance = await token.balanceOf(miner.address);
    expect(balance).to.be.gt(0);
  });
});
```

---

## Resources

- **Contract Source:** [GitHub](https://github.com/muvsatl/inai-protocol)
- **Block Explorer:** [BaseScan](https://basescan.org)
- **Base Docs:** [docs.base.org](https://docs.base.org)
- **Ethers.js:** [docs.ethers.org](https://docs.ethers.org)
- **Web3.py:** [web3py.readthedocs.io](https://web3py.readthedocs.io)

---

## Support

- **Discord:** [discord.gg/uc8Z9B7Xzj](https://discord.gg/uc8Z9B7Xzj)
- **GitHub Issues:** For bugs and feature requests
- **BaseScan:** Check transaction details

---

Built with ⬡ for builders everywhere.