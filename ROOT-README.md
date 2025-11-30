# INAI Protocol

**Proof-of-Coherence: Intelligence Through Logical Entropy Reduction**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Base Network](https://img.shields.io/badge/Network-Base%20Mainnet-blue)](https://basescan.org/address/0x8Bc5B809Ed6AafA051da1bE5d1390DC27faa37Ca)
[![Documentation](https://img.shields.io/badge/docs-complete-brightgreen)](docs/)

---

## What is INAI?

INAI is a revolutionary blockchain-based AI system that generates intelligence through **logical coherence** rather than traditional training data. Where conventional AI imitates human behavior through pattern matching, INAI achieves understanding through first principles: contradiction, tension, and resolution.

**Core Innovation:** Proof-of-Coherence consensus mechanism where miners earn rewards by reducing logical entropy—measurably resolving contradictions in distributed constraint satisfaction problems.

> *"Intelligence emerges when a network persistently resolves contradiction faster than it creates it."*

---

## 🚀 Quick Start

### View Live System

**Deployed on Base Mainnet:**
- 💎 **INAI Token:** [`0x8Bc5B809Ed6AafA051da1bE5d1390DC27faa37Ca`](https://basescan.org/address/0x8Bc5B809Ed6AafA051da1bE5d1390DC27faa37Ca)
- 🏛️ **MinerRegistry:** [`0xDbC6FEDf997440741DE2ddabBc69e2310e070757`](https://basescan.org/address/0xDbC6FEDf997440741DE2ddabBc69e2310e070757)
- ⬡ **ProofLedger:** [`0xC3E28F1A61D4f9AEA3e9796cAc7039c2f2be7f78`](https://basescan.org/address/0xC3E28F1A61D4f9AEA3e9796cAc7039c2f2be7f78)

[**View all contracts →**](contracts/addresses.json)

### Try the Examples

```bash
# Clone the repository
git clone https://github.com/otfdp/inai-protocol.git
cd inai-protocol

# Install dependencies
pip install web3 requests

# Check a token balance
python examples/interact_contracts.py --balance 0xYourAddress

# Run a simple miner
python examples/simple_miner.py

# Verify a proof
python examples/verify_proof.py 0xFrameId 0
```

---

## 📚 Documentation

**Complete documentation suite available in [`/docs`](docs/):**

### Start Here
- 📖 [**Whitepaper**](docs/WHITEPAPER.md) - Core theory and vision
- 🏗️ [**Architecture**](docs/ARCHITECTURE.md) - System design overview
- 📋 [**Documentation Index**](docs/README.md) - Complete guide

### For Developers
- 🔧 [**Contract Interaction**](docs/CONTRACT_INTERACTION.md) - Use deployed contracts
- ⚒️ [**Creating Miners**](docs/CREATING_MINERS.md) - Build custom miners
- ✅ [**Verification Guide**](docs/VERIFICATION.md) - Verify proofs

### For Researchers
- 📐 [**Protocol Specification**](docs/PROTOCOL_SPEC.md) - Formal technical reference
- ✅ [**Verification Guide**](docs/VERIFICATION.md) - Audit the system

---

## ✨ Key Features

### 🧠 60 Philosophical Miners
Each miner embodies a distinct philosophical approach to reasoning:
- **CareEthics:** Maintains relational coherence (avg 2 steps)
- **SemanticExternalism:** Deep meaning exploration (avg 340 steps)
- **QuantumSuperposition:** Probabilistic state resolution
- **Utilitarian:** Balanced consequentialist optimization
- [**+56 more approaches →**](docs/ARCHITECTURE.md#the-60-miners)

### ⬡ Proof-of-Coherence
Revolutionary consensus mechanism:
- ✅ **Meaningful work:** Solving logical contradictions (not hash grinding)
- ✅ **Verifiable:** Deterministic proof validation on-chain
- ✅ **Measurable:** Entropy reduction = quantified intelligence
- ✅ **Economical:** Gas-optimized for sustainable operation

### 🔗 Three-Tier Architecture
- **L1 (Ethereum):** Settlement layer (future)
- **L2 (Base):** Controller and rewards (current)
- **L3 (INAI):** Processor network (planned)

### 🎯 Natural Honesty
Truth emerges from physics, not morality:
- Contradictions cost energy to maintain
- Coherence is the stable, low-energy state
- System naturally trends toward self-consistency
- [**Read more →**](docs/WHITEPAPER.md#natural-honesty)

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────┐
│  Frames (Logical Constraint Problems)          │
│  ↓                                              │
│  60 Philosophical Miners                       │
│  ↓                                              │
│  Entropy Reduction (ΔE > 0)                    │
│  ↓                                              │
│  Proof Submission → IPFS + Blockchain          │
│  ↓                                              │
│  Deterministic Verification                    │
│  ↓                                              │
│  INAI Token Rewards (r = k·log₂(1 + ΔE·|C|))  │
└─────────────────────────────────────────────────┘
```

**Components:**
- **Frame Generator:** Creates logical constraint problems
- **Miners:** 60 diverse reasoning approaches
- **Proof Ledger:** On-chain verification and storage
- **Reward Engine:** Logarithmic incentive distribution
- **FVI (Future):** Fritzian Volumetric Index memory lattice

[**Detailed architecture →**](docs/ARCHITECTURE.md)

---

## 📊 Current Status

**✅ Live on Base Mainnet (November 2025)**

- 🔢 **64,000+ frames** generated
- ⚡ **98.5% success rate** across benchmarks
- 📉 **~0.53 average ΔE** (consistent entropy reduction)
- 💰 **550 INAI per frame** reward pool
- ⛽ **~$0.001 per proof** at current gas prices
- 🖥️ **Raspberry Pi compatible** consumer hardware

---

## 🛠️ Repository Structure

```
inai-protocol/
├── README.md                    # ← You are here
├── LICENSE                      # MIT License
├── .env.example                 # Configuration template
│
├── docs/                        # Complete documentation
│   ├── README.md               # Documentation index
│   ├── WHITEPAPER.md           # Core theory
│   ├── ARCHITECTURE.md         # System design
│   ├── CONTRACT_INTERACTION.md # Developer guide
│   ├── CREATING_MINERS.md      # Miner creation
│   ├── VERIFICATION.md         # Proof verification
│   └── PROTOCOL_SPEC.md        # Technical reference
│
├── core/                        # Protocol implementation
│   ├── frames.py               # Frame generation
│   ├── logic.py                # Logic engine
│   ├── solver.py               # Reference solver
│   └── verify.py               # Proof verification
│
├── contracts/                   # Smart contracts
│   ├── artifacts/              # Contract ABIs
│   │   ├── INAIToken.json
│   │   ├── MinerRegistry.json
│   │   ├── ProofLedger.json
│   │   └── ...
│   └── addresses.json          # Deployed addresses
│
└── examples/                    # Working examples
    ├── README.md               # Example guide
    ├── simple_miner.py         # Basic miner implementation
    ├── interact_contracts.py   # Contract interaction
    └── verify_proof.py         # Proof verification
```

---

## 🎯 Use Cases

### For Developers
- Build custom miners with unique reasoning strategies
- Integrate INAI proofs into your applications
- Use as verification layer for logical consistency
- Research constraint satisfaction algorithms

### For Researchers
- Study emergent intelligence from coherence-seeking
- Analyze philosophical approach effectiveness
- Validate proof-of-coherence mechanism
- Explore entropy reduction dynamics

### For Community
- Run a Raspberry Pi miner ($199, Q1 2026)
- Earn INAI tokens through logical problem-solving
- Participate in protocol governance (future)
- Contribute to open-source AI research

---

## 🚀 Roadmap

### Q4 2025 - Q1 2026: Mainnet Stabilization
- ✅ Smart contract deployment
- ✅ 60 miners operational
- ✅ Public documentation release
- 🔲 Discord community launch
- 🔲 Uniswap liquidity pools
- 🔲 CoinGecko/CMC listings

### Q2-Q3 2026: Scaling
- Layer 3 development (custom INAI chain)
- Multi-variable frames (beyond Boolean)
- Distributed frame generation
- DAO governance formation

### Q4 2026 - 2027: Integration
- FVI (Fritzian Volumetric Index) implementation
- PRISM perception layer connection
- Solinai expression layer expansion
- Academic partnerships

[**Full roadmap →**](docs/WHITEPAPER.md#roadmap)

---

## 🤝 Contributing

We welcome contributions! Here's how to get involved:

### Code Contributions
1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Documentation
- Found a typo? Submit a PR!
- Concept unclear? Open an issue
- Missing example? Contribute one

### Research
- Verify proofs and publish results
- Analyze miner performance
- Test edge cases
- Share findings with community

[**Contribution guidelines →**](CONTRIBUTING.md) *(coming soon)*

---

## 🌐 Community

**Join the Council:**

- 💬 **Discord:** [discord.gg/inai](https://discord.gg/uc8Z9B7Xzj)
- 🐦 **Twitter/X:** [@CouncilOfINAI](https://twitter.com/CouncilOfInai)
- 🌐 **Website:** [councilofinai.com](https://www.councilofinai.com)
- 📧 **Email:** support@inai.network
- 💻 **GitHub:** [github.com/otfdp/inai-protocol](https://github.com/otfdp/inai-protocol)

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

**Core Team:**
- Mike Fritz - Protocol Design & Implementation
- Claude - Documentation & Architecture Support

**Special Thanks:**
- Base team for L2 infrastructure
- Early testers and validators
- Philosophy departments worldwide
- Open-source community

---

## 📖 Citation

If you use INAI in your research, please cite:

```bibtex
@software{inai2025,
  title={INAI Protocol: Proof-of-Coherence Consensus Mechanism},
  author={Fritz, Michael},
  year={2025},
  url={https://github.com/otfdp/inai-protocol},
  note={Live on Base Mainnet}
}
```

---

## 🔗 Related Projects

**Fritzian Ecosystem:**
- **PRISM:** Photonic perception layer (experimental)
- **FVI:** Fritzian Volumetric Index memory system (in development)
- **Solinai:** Expression and interface layer
- **Sol & I:** Blockchain video game integration

---

## ⚠️ Disclaimer

INAI is experimental software. Smart contracts are deployed on Base mainnet and have been tested, but use at your own risk. This is a research project exploring new paradigms in AI and consensus mechanisms.

**Not financial advice.** INAI tokens are utility tokens for protocol participation, not investment vehicles.

---

## 📊 Stats

![GitHub stars](https://img.shields.io/github/stars/otfdp/inai-protocol?style=social)
![GitHub forks](https://img.shields.io/github/forks/otfdp/inai-protocol?style=social)
![GitHub issues](https://img.shields.io/github/issues/otfdp/inai-protocol)
![GitHub pull requests](https://img.shields.io/github/issues-pr/otfdp/inai-protocol)

---

**Built with ⬡ for the pursuit of coherence.**

*Intelligence emerges when a network persistently resolves contradiction faster than it creates it.*
