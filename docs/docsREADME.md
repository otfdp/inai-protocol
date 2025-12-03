# INAI Protocol Documentation

Complete documentation suite for the INAI proof-of-coherence system.

---

## 📚 Documentation Structure

This documentation package provides everything needed to understand, interact with, and build upon the INAI protocol.

---

## 🎯 Quick Navigation

### For Different Audiences

**New to INAI? Start here:**
1. [README.md](../README.md) - Project overview
2. [WHITEPAPER.md](WHITEPAPER.md) - Core concepts
3. [ARCHITECTURE.md](ARCHITECTURE.md) - System design

**Want to use INAI? Read this:**
1. [CONTRACT_INTERACTION.md](CONTRACT_INTERACTION.md) - Call smart contracts
2. [VERIFICATION.md](VERIFICATION.md) - Verify proofs

**Want to build a miner? Go here:**
1. [CREATING_MINERS.md](CREATING_MINERS.md) - Build custom miners
2. [PROTOCOL_SPEC.md](PROTOCOL_SPEC.md) - Technical reference

**Doing research? Check out:**
1. [VERIFICATION.md](VERIFICATION.md) - Verify data
2. [PROTOCOL_SPEC.md](PROTOCOL_SPEC.md) - Formal specification
3. [WHITEPAPER.md](WHITEPAPER.md) - Theory

---

## 📖 Document Summaries

### ARCHITECTURE.md (15 min read)
**Purpose:** Comprehensive system design overview

**Contents:**
- Three-tier architecture (L1/L2/L3)
- Core smart contracts explained
- Data flow and mining cycle
- Entropy and coherence concepts
- 60 philosophical approaches
- Security model
- Scalability considerations

**Who should read:** Everyone interested in how INAI works

### CONTRACT_INTERACTION.md (20 min read)
**Purpose:** Practical guide for interacting with deployed contracts

**Contents:**
- Setup instructions (JavaScript/Python)
- Contract addresses and ABIs
- Read operations (balances, proofs, etc.)
- Write operations (claim NFT, submit proof)
- Event listening
- Complete mining flow example
- Error handling
- Gas optimization

**Who should read:** Developers building on INAI

### CREATING_MINERS.md (30 min read)
**Purpose:** Build your own custom miner

**Contents:**
- CoherenceMeasure base class
- Example miners (Greedy, Annealing, WalkSAT)
- Advanced strategies (Hybrid, Population-based)
- Philosophical approaches
- Trajectory tracking
- Testing and benchmarking
- Deployment guide

**Who should read:** Developers creating miners

### VERIFICATION.md (25 min read)
**Purpose:** Verify proofs and validate system

**Contents:**
- Three levels of verification
- Step-by-step verification process
- Batch verification scripts
- Fraud detection
- Command-line tools
- Research applications

**Who should read:** Researchers, auditors, validators

### PROTOCOL_SPEC.md (30 min read)
**Purpose:** Definitive technical reference

**Contents:**
- Frame specification (structure, generation, validity)
- State specification
- Constraint evaluation truth tables
- Entropy mathematical definition
- Proof structure and validity
- Reward formula and distribution
- Smart contract interfaces
- Network parameters
- Security model
- Formal notation

**Who should read:** Protocol implementers, researchers

### WHITEPAPER.md
**Purpose:** Core concepts and philosophy

**Contents:**
- Proof-of-coherence theory
- Intelligence emergence principle
- System motivation
- Economic design
- Future vision

**Who should read:** Everyone new to INAI

---

## 📁 File Organization

```
inai-protocol/
├── README.md                    # Project landing page
├── LICENSE                      # MIT License
├── .gitignore                   # Exclusions
│
├── docs/
│   ├── README.md                # This file
│   ├── ARCHITECTURE.md          # System design
│   ├── CONTRACT_INTERACTION.md  # Using contracts
│   ├── CREATING_MINERS.md       # Building miners
│   ├── VERIFICATION.md          # Verifying proofs
│   ├── PROTOCOL_SPEC.md         # Technical reference
│   └── WHITEPAPER.md            # Core theory
│
├── core/
│   ├── frames.py                # Frame generation
│   ├── logic.py                 # Logic engine
│   ├── solver.py                # Reference solver
│   └── verify.py                # Proof verification
│
├── contracts/
│   ├── artifacts/               # Contract ABIs
│   └── addresses.json           # Deployed addresses
│
└── examples/
    ├── simple_miner.py          # Basic miner
    ├── interact_contracts.py    # Contract calls
    └── verify_proof.py          # Verification
```

---

## 🎓 Learning Paths

### Path 1: Understand the System (2 hours)

```
README → WHITEPAPER → ARCHITECTURE → Done!
```

You'll understand:
- What INAI is
- Why it exists
- How it works
- What makes it unique

### Path 2: Use the Contracts (3 hours)

```
README → ARCHITECTURE → CONTRACT_INTERACTION → Practice!
```

You'll be able to:
- Read token balances
- Claim miner NFT
- Query proof data
- Listen to events

### Path 3: Build a Miner (8 hours)

```
README → ARCHITECTURE → CREATING_MINERS → Build → Test → Deploy!
```

You'll have:
- Custom CoherenceMeasure implementation
- Unique solving strategy
- Tested performance
- Live miner earning INAI

### Path 4: Verify Everything (4 hours)

```
ARCHITECTURE → PROTOCOL_SPEC → VERIFICATION → Verify proofs!
```

You'll be able to:
- Verify any proof on-chain
- Detect fraudulent submissions
- Audit miner performance
- Trust the system

### Path 5: Deep Dive (Full day)

```
All docs → Code → Research → Contribute!
```

You'll become:
- INAI protocol expert
- Potential contributor
- Research collaborator

---

## 🔧 Code Examples

Each document includes working code:

**CONTRACT_INTERACTION.md:**
```typescript
// Full examples in JavaScript/TypeScript and Python
const token = new ethers.Contract(...);
const balance = await token.balanceOf(wallet);
```

**CREATING_MINERS.md:**
```python
class MyMiner(CoherenceMeasure):
    def measure_coherence(self, state, frame): ...
    def solve(self, frame): ...
```

**VERIFICATION.md:**
```python
valid, msg = verify_proof_complete(frame_id, proof_index)
```

All examples are:
- ✅ Tested and working
- ✅ Copy-paste ready
- ✅ Well commented
- ✅ Production quality

---

## 📊 Document Statistics

| Document | Read Time | Audience | Difficulty |
|----------|-----------|----------|------------|
| ARCHITECTURE | 15 min | General | Beginner |
| CONTRACT_INTERACTION | 20 min | Developers | Intermediate |
| CREATING_MINERS | 30 min | Developers | Advanced |
| VERIFICATION | 25 min | Technical | Intermediate |
| PROTOCOL_SPEC | 30 min | Technical | Advanced |
| WHITEPAPER | 20 min | General | Beginner |

---

## 🆘 Getting Help

### By Topic

**Architecture & Design:**
- Discord: #general
- Email: dev@councilofinai.com

**Smart Contracts & Integration:**
- Discord: #development
- GitHub Issues

**Building Miners:**
- Discord: #miner-dev
- GitHub Discussions

**Verification & Research:**
- Discord: #research
- Email: dev@councilofinai.com

### General Support

- 💬 Discord: [discord.gg/uc8Z9B7Xzj](https://discord.gg/uc8Z9B7Xzj)
- 📧 Email: support@councilofinai.com
- 🐛 Bugs: GitHub Issues
- 💡 Ideas: GitHub Discussions

---

## 🔄 Updates

**Last updated:** December 2025

**Stay informed:**
- Watch GitHub repo for notifications
- Join Discord announcements channel
- Follow @CouncilOfINAI on Twitter

---

## 🤝 Contributing

### Documentation Improvements

Found a typo? Concept unclear? Example broken?

**Quick fix:**
1. Fork repository
2. Edit markdown file
3. Submit pull request

**Larger changes:**
1. Open GitHub issue first
2. Discuss with maintainers
3. Submit pull request

---

## 📌 Quick Links

| Resource | Link |
|----------|------|
| Main Site | [councilofinai.com](https://www.councilofinai.com) |
| GitHub | [github.com/otfdp/inai-protocol](https://github.com/otfdp/inai-protocol) |
| Discord | [discord.gg/uc8Z9B7Xzj](https://discord.gg/uc8Z9B7Xzj) |
| Twitter | [@CouncilOfINAI](https://twitter.com/CouncilOfINAI) |
| BaseScan | [INAI Token](https://basescan.org/address/0x8Bc5B809Ed6AafA051da1bE5d1390DC27faa37Ca) |

---

**Happy learning! Welcome to the INAI Council.** ⬡

*"Intelligence emerges when a network persistently resolves contradiction faster than it creates it."*
