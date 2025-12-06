#!/usr/bin/env python3
"""
INAI Contract Interaction Example

Demonstrates how to interact with deployed INAI smart contracts on Base mainnet.
Shows reading data, checking balances, and querying proofs.

Requirements:
    pip install web3

Usage:
    python interact_contracts.py --balance 0xYourAddress
    python interact_contracts.py --miner-info 0xMinerAddress
    python interact_contracts.py --proof 0xFrameId 0
"""

import sys
import json
import argparse
from pathlib import Path
from web3 import Web3

# Contract addresses on Base mainnet
ADDRESSES = {
    'INAIToken': '0x8Bc5B809Ed6AafA051da1bE5d1390DC27faa37Ca',
    'MinerRegistry': '0x88b9fEdA0D73cDd03A40d600216049bf2963a275',
    'ProofLedger': '0xa0fEAa005789b48b529D660132B1E0B823e0853c',
    'CouncilRewards': '0x8c152de9ea0FDD80d09dAEf762b2201DdD4749B2',
    'MarketplaceRegistry': '0x71C07847E87ACce29ca00baCf830dB7b018f41d2',
    'CouncilAccess': '0x641703f807e89373d7EdeD2bBf245D1b2F9AF153',
}

# Base mainnet RPC
BASE_RPC = 'https://mainnet.base.org'


def load_abi(contract_name):
    """Load ABI from artifacts directory."""
    artifact_path = Path(__file__).parent.parent / 'contracts' / 'artifacts' / 'contracts'
    
    # Map contract names to artifact paths
    paths = {
        'INAIToken': artifact_path / 'INAIToken.sol' / 'INAIToken.json',
        'MinerRegistry': artifact_path / 'MinerRegistry.sol' / 'MinerRegistry.json',
        'ProofLedger': artifact_path / 'ProofLedger.sol' / 'ProofLedger.json',
        'CouncilRewards': artifact_path / 'CouncilRewards.sol' / 'CouncilRewards.json',
    }
    
    if contract_name not in paths:
        raise ValueError(f"Unknown contract: {contract_name}")
    
    with open(paths[contract_name]) as f:
        artifact = json.load(f)
        return artifact['abi']


def check_balance(w3, address):
    """Check INAI token balance."""
    print(f"\n{'='*60}")
    print("INAI TOKEN BALANCE")
    print(f"{'='*60}\n")
    
    # Load contract
    abi = load_abi('INAIToken')
    token = w3.eth.contract(address=ADDRESSES['INAIToken'], abi=abi)
    
    # Get balance
    balance_wei = token.functions.balanceOf(address).call()
    balance_ether = w3.from_wei(balance_wei, 'ether')
    
    print(f"Address: {address}")
    print(f"Balance: {balance_ether} INAI")
    
    # Get total supply for context
    total_supply = token.functions.totalSupply().call()
    total_supply_ether = w3.from_wei(total_supply, 'ether')
    
    print(f"\nTotal Supply: {total_supply_ether} INAI")
    
    if balance_wei > 0:
        percentage = (balance_wei / total_supply) * 100
        print(f"Your share: {percentage:.6f}%")


def check_miner_info(w3, address):
    """Check miner registry information."""
    print(f"\n{'='*60}")
    print("MINER INFORMATION")
    print(f"{'='*60}\n")
    
    # Load contract
    abi = load_abi('MinerRegistry')
    registry = w3.eth.contract(address=ADDRESSES['MinerRegistry'], abi=abi)
    
    # Check if has miner NFT
    has_nft = registry.functions.hasMinerNFT(address).call()
    
    print(f"Address: {address}")
    print(f"Has Miner NFT: {'✅ Yes' if has_nft else '❌ No'}")
    
    if has_nft:
        try:
            # Get miner info (implementation dependent on contract)
            # This is a placeholder - adjust based on actual contract methods
            print("\nMiner Details:")
            print("  (Call getMinerInfo() for full details)")
            print("  Note: Implement based on your contract's actual methods")
        except Exception as e:
            print(f"\n⚠️  Could not fetch detailed info: {e}")


def check_proof(w3, frame_id, proof_index):
    """Check proof details."""
    print(f"\n{'='*60}")
    print("PROOF DETAILS")
    print(f"{'='*60}\n")
    
    # Load contract
    abi = load_abi('ProofLedger')
    ledger = w3.eth.contract(address=ADDRESSES['ProofLedger'], abi=abi)
    
    try:
        # Get proof (adjust based on actual return structure)
        proof = ledger.functions.getProof(frame_id, proof_index).call()
        
        print(f"Frame ID: {frame_id}")
        print(f"Proof Index: {proof_index}")
        print(f"\nProof Data:")
        print(f"  Miner: {proof[0]}")
        print(f"  Operator: {proof[1]}")
        print(f"  Delta E: {proof[2] / 10**18:.6f}")
        print(f"  Timestamp: {proof[3]}")
        print(f"  Trajectory CID: {proof[4]}")
        print(f"  Verified: {'✅' if proof[5] else '❌'}")
        
    except Exception as e:
        print(f"❌ Error fetching proof: {e}")
        print("\nNote: Make sure frame_id is bytes32 format (0x...)")


def get_frame_proof_count(w3, frame_id):
    """Get total number of proofs for a frame."""
    print(f"\n{'='*60}")
    print("FRAME PROOF COUNT")
    print(f"{'='*60}\n")
    
    abi = load_abi('ProofLedger')
    ledger = w3.eth.contract(address=ADDRESSES['ProofLedger'], abi=abi)
    
    try:
        count = ledger.functions.getFrameProofCount(frame_id).call()
        print(f"Frame ID: {frame_id}")
        print(f"Total Proofs: {count}")
    except Exception as e:
        print(f"❌ Error: {e}")


def show_contract_info(w3):
    """Display basic contract information."""
    print(f"\n{'='*60}")
    print("INAI CONTRACT ADDRESSES (Base Mainnet)")
    print(f"{'='*60}\n")
    
    for name, address in ADDRESSES.items():
        print(f"{name:20} {address}")
    
    print(f"\nRPC Endpoint: {BASE_RPC}")
    print(f"Chain ID: 8453 (Base Mainnet)")
    print(f"Block Explorer: https://basescan.org")


def main():
    parser = argparse.ArgumentParser(
        description='Interact with INAI smart contracts',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Check INAI token balance
  python interact_contracts.py --balance 0x1234567890123456789012345678901234567890
  
  # Check miner information
  python interact_contracts.py --miner-info 0x1234567890123456789012345678901234567890
  
  # Get proof details
  python interact_contracts.py --proof 0xabcd1234... 0
  
  # Get frame proof count
  python interact_contracts.py --frame-proofs 0xabcd1234...
  
  # Show contract addresses
  python interact_contracts.py --contracts
        """
    )
    
    parser.add_argument('--balance', metavar='ADDRESS', help='Check INAI balance')
    parser.add_argument('--miner-info', metavar='ADDRESS', help='Check miner information')
    parser.add_argument('--proof', nargs=2, metavar=('FRAME_ID', 'INDEX'), 
                       help='Get proof details')
    parser.add_argument('--frame-proofs', metavar='FRAME_ID', 
                       help='Get proof count for frame')
    parser.add_argument('--contracts', action='store_true', 
                       help='Show contract addresses')
    parser.add_argument('--rpc', default=BASE_RPC, help='Custom RPC endpoint')
    
    args = parser.parse_args()
    
    # Show help if no arguments
    if len(sys.argv) == 1:
        parser.print_help()
        return 0
    
    # Connect to Base
    print(f"\n🔗 Connecting to Base mainnet...")
    print(f"   RPC: {args.rpc}")
    
    try:
        w3 = Web3(Web3.HTTPProvider(args.rpc))
        
        # Check connection
        if not w3.is_connected():
            print("❌ Failed to connect to RPC endpoint")
            return 1
        
        block = w3.eth.block_number
        print(f"✅ Connected! Current block: {block}\n")
        
    except Exception as e:
        print(f"❌ Connection error: {e}")
        return 1
    
    # Execute requested action
    try:
        if args.contracts:
            show_contract_info(w3)
        
        if args.balance:
            check_balance(w3, args.balance)
        
        if args.miner_info:
            check_miner_info(w3, args.miner_info)
        
        if args.proof:
            frame_id, index = args.proof
            check_proof(w3, frame_id, int(index))
        
        if args.frame_proofs:
            get_frame_proof_count(w3, args.frame_proofs)
        
        print()  # Empty line at end
        return 0
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())
