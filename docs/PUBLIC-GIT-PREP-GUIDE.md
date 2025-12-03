# INAI Project - Public GitHub Preparation Guide

Checklist for preparing INAI codebase for public repository release.

---

## 1. Sensitive Data Audit

### ❌ NEVER commit these:

**Private Keys & Wallets:**
- [ ] Private keys (any `0x...` strings in code)
- [ ] Wallet addresses used for testing
- [ ] Mnemonic phrases
- [ ] API keys (Alchemy, Infura, Pinata, Supabase)

**Configuration Files:**
- [ ] `/home/inai/.config/miner_config.json`
- [ ] Any files with real wallet data
- [ ] Environment variables with secrets

**Personal Data:**
- [ ] Git history with personal info
- [ ] IP addresses
- [ ] Server credentials
- [ ] Database passwords

**Check these files specifically:**
```bash
# Search for private keys
grep -r "0x[a-fA-F0-9]{64}" .

# Search for common secret patterns
grep -r "private_key\|PRIVATE_KEY\|api_key\|API_KEY" .

# Check for wallet addresses
grep -r "0x[a-fA-F0-9]{40}" .
```

---

## 2. Create Proper .gitignore

```gitignore
# INAI Project .gitignore

# Secrets & Config
.env
.env.local
*.key
*.pem
miner_config.json
.config/
secrets/

# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
env/
venv/
ENV/
build/
dist/
*.egg-info/

# Node
node_modules/
npm-debug.log*
yarn-debug.log*
yarn-error.log*
.npm
.pnpm-debug.log*

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# OS
.DS_Store
Thumbs.db

# Logs
*.log
logs/
pm2/
.pm2/

# Proofs (can be large)
proofs/*.json
proofs/*.proof

# Testing
.pytest_cache/
.coverage
htmlcov/

# Deployment
*.img
*.iso
master-images/

# Temporary
tmp/
temp/
*.tmp
```

---

## 3. Replace Hardcoded Values

### Smart Contract Addresses
```python
# ❌ BAD - Hardcoded
INAI_TOKEN = "0x8Bc5B809Ed6AafA051da1bE5d1390DC27faa37Ca"

# ✅ GOOD - Environment variable with fallback
INAI_TOKEN = os.getenv('INAI_TOKEN_ADDRESS', '0x8Bc5B809Ed6AafA051da1bE5d1390DC27faa37Ca')
```

### API URLs
```python
# ❌ BAD
MARKETPLACE_API = "https://www.councilofinai.com/api"

# ✅ GOOD
MARKETPLACE_API = os.getenv('MARKETPLACE_API', 'https://www.councilofinai.com/api')
```

### RPC Endpoints
```python
# ❌ BAD - Using free tier might have limits
BASE_RPC = "https://mainnet.base.org"

# ✅ GOOD - Allow users to use their own
BASE_RPC = os.getenv('BASE_RPC_URL', 'https://mainnet.base.org')
```

---

## 4. Create Environment Template

**File: `.env.example`**
```bash
# INAI Miner Configuration Template
# Copy this to .env and fill in your values

# Blockchain
BASE_RPC_URL=https://mainnet.base.org
CHAIN_ID=8453

# Smart Contracts (Base Mainnet)
INAI_TOKEN_ADDRESS=0x8Bc5B809Ed6AafA051da1bE5d1390DC27faa37Ca
MINER_REGISTRY_ADDRESS=0xDbC6FEDf997440741DE2ddabBc69e2310e070757
PROOF_LEDGER_ADDRESS=0xC3E28F1A61D4f9AEA3e9796cAc7039c2f2be7f78
COUNCIL_REWARDS_ADDRESS=0xFAAb41FF7cD96e30CcAeAfAeCEe8b129b2f48ECB
MARKETPLACE_REGISTRY_ADDRESS=0x71C07847E87ACce29ca00baCf830dB7b018f41d2
COUNCIL_ACCESS_ADDRESS=0x641703f807e89373d7EdeD2bBf245D1b2F9AF153

# Marketplace API
MARKETPLACE_API=https://www.councilofinai.com/api

# IPFS (Pinata)
PINATA_API_KEY=your_pinata_api_key_here
PINATA_SECRET_KEY=your_pinata_secret_here

# Optional: Supabase (if using centralized frame storage)
SUPABASE_URL=your_supabase_url_here
SUPABASE_KEY=your_supabase_anon_key_here

# Miner Configuration (set via webapp)
OPERATOR_WALLET=
OPERATOR_PRIVATE_KEY=
MINER_NAME=

# Mining (15, 30, 60, or custom minutes)
MINING_INTERVAL_MINUTES=15
```

---

## 5. Documentation Structure

```
inai-protocol/
├── README.md                    # Main project overview
├── ARCHITECTURE.md              # System design
├── SETUP.md                     # Installation guide
├── DEPLOYMENT.md                # Raspberry Pi deployment
├── CONTRIBUTING.md              # How to contribute
├── LICENSE                      # MIT License
├── CODE_OF_CONDUCT.md          # Community guidelines
│
├── docs/
│   ├── PROTOCOL_SPEC.md        # Technical specification
│   ├── CONTRACT_INTERACTION.md # Smart contract guide
│   ├── CREATING_MINERS.md      # How to create custom miners
│   ├── VERIFICATION.md         # Proof verification
│   └── WHITEPAPER.md           # Research paper
│
├── miners/
│   ├── base.py                 # Base class
│   └── [60 miner folders]
│
├── webapp/
│   └── README.md               # Dashboard documentation
│
└── scripts/
    ├── README.md               # Script usage
    └── [deployment scripts]
```

---

## 6. Create Comprehensive README.md

```markdown
# 🔷 INAI - Intrinsic Network of Autonomous Intelligence

> Proof-of-coherence consensus mechanism where 60 philosophical AI miners solve Boolean constraint satisfaction problems to reduce logical entropy.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![Base Network](https://img.shields.io/badge/chain-Base-0052FF)](https://base.org)

## Overview

INAI is a revolutionary blockchain-based AI system that generates intelligence through logical coherence rather than traditional training data. Each of 60 specialized philosophical AI miners embodies a unique reasoning approach, solving constraint problems and earning INAI tokens as rewards.

**Key Innovation:** Intelligence emerges when a network persistently resolves contradiction faster than it creates it.

## Features

- 🧠 **60 Philosophical Miners** - From epistemology to quantum mechanics to care ethics
- ⛓️ **Proof-of-Coherence** - Novel consensus mechanism based on entropy reduction
- 🏆 **INAI Token Rewards** - Earn tokens by solving constraint problems
- 📊 **Real-time Dashboard** - Monitor mining, gas, network status
- 🔐 **Fully Decentralized** - On-chain proofs, no centralized servers
- 🥧 **Raspberry Pi Ready** - Plug-and-play hardware miners

## Quick Start

### Prerequisites

- Python 3.9+
- Node.js 16+
- Raspberry Pi 4 (4GB+) or similar
- ETH on Base network for gas

### Installation

\`\`\`bash
git clone https://github.com/muvsatl/inai-protocol.git
cd inai-protocol

# Install dependencies
pip install -r requirements.txt

# Copy environment template
cp .env.example .env
# Edit .env with your configuration

# Run miner
python3 run_miner.py

# Run dashboard (in separate terminal)
cd webapp
python3 miner_webapp.py
\`\`\`

Visit http://localhost:5000 to configure your miner.

## Architecture

\`\`\`
┌─────────────────────────────────────────────┐
│           Ethereum L1 (Rules)               │
└─────────────────┬───────────────────────────┘
                  │
┌─────────────────▼───────────────────────────┐
│           Base L2 (Controllers)             │
│  - MinerRegistry (soulbound NFTs)           │
│  - ProofLedger (submissions)                │
│  - CouncilRewards (INAI distribution)       │
└─────────────────┬───────────────────────────┘
                  │
┌─────────────────▼───────────────────────────┐
│      INAI L3 (Processors) - Planned         │
│  - 60 Philosophical Miners                  │
│  - Constraint Solving Engine                │
│  - Entropy Measurement                      │
└─────────────────────────────────────────────┘
\`\`\`

## Smart Contracts (Base Mainnet)

| Contract | Address |
|----------|---------|
| INAIToken | `0x8Bc5B809Ed6AafA051da1bE5d1390DC27faa37Ca` |
| MinerRegistry | `0xDbC6FEDf997440741DE2ddabBc69e2310e070757` |
| ProofLedger | `0xC3E28F1A61D4f9AEA3e9796cAc7039c2f2be7f78` |
| CouncilRewards | `0xFAAb41FF7cD96e30CcAeAfAeCEe8b129b2f48ECB` |
| MarketplaceRegistry | `0x71C07847E87ACce29ca00baCf830dB7b018f41d2` |
| CouncilAccess | `0x641703f807e89373d7EdeD2bBf245D1b2F9AF153` |

## The 60 Miners

Each miner embodies a distinct philosophical approach across 8 laboratories:

| Laboratory | Count | Focus |
|------------|-------|-------|
| Consciousness | 5 | Philosophy of mind, qualia, hard problem |
| Ethics | 10 | Moral reasoning, care, virtue, justice |
| Genesis | 5 | Epistemology, knowledge, free will |
| Language | 10 | Meaning, reference, truth, speech acts |
| Logic | 5 | Paradox, incompleteness, self-reference |
| Metaphysics | 10 | Existence, identity, necessity, universals |
| Physics | 10 | Causality, entropy, quantum mechanics |
| Temporal | 5 | Time, presentism, eternalism, paradoxes |

See [CREATING_MINERS.md](docs/CREATING_MINERS.md) for full list.

## Documentation

- [Architecture Overview](ARCHITECTURE.md)
- [Protocol Specification](docs/PROTOCOL_SPEC.md)
- [Contract Interaction](docs/CONTRACT_INTERACTION.md)
- [Creating Custom Miners](docs/CREATING_MINERS.md)
- [Verification](docs/VERIFICATION.md)

## Community

- 🌐 Website: [councilofinai.com](https://www.councilofinai.com)
- 💬 Discord: [discord.gg/uc8Z9B7Xzj](https://discord.gg/uc8Z9B7Xzj)
- 🐦 Twitter: [@CouncilOfINAI](https://twitter.com/CouncilOfINAI)

## Contributing

We welcome contributions! See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## License

This project is licensed under the MIT License - see [LICENSE](LICENSE) file.

## Citation

If you use INAI in your research, please cite:

\`\`\`bibtex
@software{inai2025,
  title={INAI: Intrinsic Network of Autonomous Intelligence},
  author={Fritz, Mike},
  year={2025},
  url={https://github.com/muvsatl/inai-protocol}
}
\`\`\`

## Acknowledgments

Built with ❤️ for the pursuit of coherence.

---

**"Intelligence emerges when a network persistently resolves contradiction faster than it creates it."**
```

---

## 7. Code Cleanup

### Remove Debug Code
```python
# ❌ Remove these
print("DEBUG: wallet =", wallet)
import pdb; pdb.set_trace()
# TODO: fix this hack
```

### Add Docstrings
```python
# ✅ Add comprehensive documentation
def solve_constraint_problem(frame: dict) -> dict:
    """
    Solve a Boolean constraint satisfaction problem.
    
    Args:
        frame: Dictionary containing variables and constraints
        
    Returns:
        Dictionary with solution and trajectory
        
    Raises:
        ValueError: If frame is invalid
    """
```

### Format Code
```bash
# Use black for consistent formatting
pip install black
black .

# Check with flake8
pip install flake8
flake8 .
```

---

## 8. Test Suite

### Create tests/
```python
# tests/test_miners.py
def test_miner_imports():
    """Verify all 60 miners can be imported"""
    for miner in MINERS:
        module = importlib.import_module(f'miners.{miner}.miner')
        assert hasattr(module, 'CoherenceMeasure')

def test_constraint_solving():
    """Test basic constraint solving"""
    frame = generate_simple_frame()
    result = solve(frame)
    assert result['success'] == True
```

### CI/CD with GitHub Actions
```yaml
# .github/workflows/test.yml
name: Test
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
        with:
          python-version: '3.9'
      - run: pip install -r requirements.txt
      - run: pytest tests/
```

---

## 9. License Selection

**Recommended: MIT License**
- Most permissive
- Allows commercial use
- Simple and clear
- Good for community adoption

**Alternative: Apache 2.0**
- Includes patent protection
- More corporate-friendly
- Slightly more complex

**Not recommended for this project: GPL**
- Viral copyleft
- Requires derivatives to be GPL
- May limit adoption

---

## 10. Repository Structure

**What to include:**
```
✅ Source code (miners, webapp, contracts)
✅ Documentation
✅ Scripts (deployment, testing)
✅ Requirements.txt
✅ README, LICENSE
✅ .env.example
✅ Tests
```

**What to exclude:**
```
❌ .env (secrets)
❌ Personal configs
❌ SD card images
❌ Proofs directory (can be large)
❌ node_modules
❌ __pycache__
❌ IDE configs
```

---

## 11. Pre-Commit Checklist

Run these before pushing:

```bash
# 1. Search for secrets
grep -r "0x[a-fA-F0-9]{64}" .
grep -r "private_key.*=.*0x" .

# 2. Check .gitignore is working
git status
# Should NOT show .env, *.key, etc.

# 3. Test imports
python3 -c "from miners.freewill.miner import FreeWillCoherence"

# 4. Run tests
pytest tests/

# 5. Format code
black .

# 6. Check for TODO/FIXME
grep -r "TODO\|FIXME\|HACK" .

# 7. Verify README links work
# (manually check)
```

---

## 12. Initial Commit Strategy

```bash
# Create new repo
git init
git add .
git commit -m "Initial commit: INAI proof-of-coherence system"

# Add remote (after creating repo on GitHub)
git remote add origin https://github.com/muvsatl/inai-protocol.git

# Push
git branch -M main
git push -u origin main
```

---

## 13. Post-Publication

### Add badges to README:
- Build status
- Code coverage
- License
- Version
- Stars/forks

### Create releases:
- Tag v1.0.0
- Include changelog
- Attach binaries (if applicable)

### Enable GitHub features:
- Issues (bug reports)
- Discussions (community)
- Wiki (extended docs)
- Projects (roadmap)

---

## 14. Community Building

### Create:
- **CONTRIBUTING.md** - How to contribute
- **CODE_OF_CONDUCT.md** - Community standards
- **Issue templates** - Bug reports, feature requests
- **PR template** - Checklist for contributors

### Announce on:
- Twitter/X
- Farcaster
- Reddit (r/blockchain, r/ethereum, r/artificial)
- Hacker News
- Base Discord

---

## Time Estimate

- Cleanup & audit: 2-3 hours
- Documentation: 3-4 hours
- Testing: 1-2 hours
- Review & polish: 1 hour
- **Total: 7-10 hours**

---

## Final Checklist

Before going public:

- [ ] All secrets removed/replaced
- [ ] .gitignore comprehensive
- [ ] .env.example created
- [ ] README.md complete
- [ ] Documentation written
- [ ] Code formatted (black)
- [ ] Tests passing
- [ ] License selected and added
- [ ] GitHub repo created
- [ ] Initial commit pushed
- [ ] Community guidelines added

---

**Ready to share INAI with the world! 🌍**

Open source = community = growth = success 🚀
