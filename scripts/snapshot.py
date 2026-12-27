"""RLUSD on Ethereum: on-chain snapshot that cross-checks the Dune queries.

Reads straight from an Ethereum RPC (no indexer):
  - RLUSD totalSupply (check for queries/01_supply_daily.sql)
  - the two Sentora Morpho Vault V2s: total assets, RLUSD left idle on the vault, RLUSD allocated
    through their adapters (check for queries/03_sentora_vaults_idle.sql)
  - RLUSD held by other DeFi venues among the largest holders

Usage:  python scripts/snapshot.py [RPC_URL]
"""
import sys
from datetime import datetime, timezone

from web3 import Web3

RPC = sys.argv[1] if len(sys.argv) > 1 else "https://ethereum-rpc.publicnode.com"
RLUSD = "0x8292Bb45bf1Ee4d140127049757C2E0fF06317eD"

VAULTS = {
    "Sentora x Spark RLUSD (sxsRLUSD)": "0xfc8c624b6080a0a780583799f2a862de936f6e22",
    "Sentora RLUSD Main (senRLUSDv2)": "0x6dc58a0fdfc8d694e571dc59b9a52eeea780e6bf",
}
OTHER_VENUES = {
    "Spark ALMProxy (Sky)": "0x1601843c5e9bc251a3272907010afa41fa18347e",
    "Morpho Blue": "0xbbbbbbbbbb9cc5e90e3b3af64bdaf62c37eeffcb",
    "Uniswap v4 PoolManager": "0x000000000004444c5dc75cb358380d2e3de08a90",
}

ERC20 = [
    {"name": "totalSupply", "inputs": [], "outputs": [{"type": "uint256"}], "stateMutability": "view", "type": "function"},
    {"name": "balanceOf", "inputs": [{"type": "address"}], "outputs": [{"type": "uint256"}], "stateMutability": "view", "type": "function"},
]
VAULT_V2 = [
    {"name": "totalAssets", "inputs": [], "outputs": [{"type": "uint256"}], "stateMutability": "view", "type": "function"},
    {"name": "adaptersLength", "inputs": [], "outputs": [{"type": "uint256"}], "stateMutability": "view", "type": "function"},
    {"name": "adapters", "inputs": [{"type": "uint256"}], "outputs": [{"type": "address"}], "stateMutability": "view", "type": "function"},
    {"name": "liquidityAdapter", "inputs": [], "outputs": [{"type": "address"}], "stateMutability": "view", "type": "function"},
]
ADAPTER = [{"name": "realAssets", "inputs": [], "outputs": [{"type": "uint256"}], "stateMutability": "view", "type": "function"}]


def m(x: int) -> str:
    return f"{x / 1e18 / 1e6:,.1f}M"


def main() -> None:
    w3 = Web3(Web3.HTTPProvider(RPC, request_kwargs={"timeout": 30}))
    block = w3.eth.get_block("latest")
    when = datetime.fromtimestamp(block["timestamp"], tz=timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    rl = w3.eth.contract(address=Web3.to_checksum_address(RLUSD), abi=ERC20)
    supply = rl.functions.totalSupply().call(block_identifier=block["number"])
    print(f"Block {block['number']:,} ({when})")
    print(f"RLUSD totalSupply on Ethereum: {supply / 1e18:,.2f}\n")

    idle_total = 0
    for name, addr in VAULTS.items():
        v = w3.eth.contract(address=Web3.to_checksum_address(addr), abi=VAULT_V2)
        total = v.functions.totalAssets().call(block_identifier=block["number"])
        idle = rl.functions.balanceOf(v.address).call(block_identifier=block["number"])
        allocated = 0
        for i in range(v.functions.adaptersLength().call(block_identifier=block["number"])):
            a = w3.eth.contract(address=v.functions.adapters(i).call(block_identifier=block["number"]), abi=ADAPTER)
            allocated += a.functions.realAssets().call(block_identifier=block["number"])
        liq = v.functions.liquidityAdapter().call(block_identifier=block["number"])
        idle_total += idle
        print(f"{name}  {addr}")
        print(f"  total assets {m(total)} | idle on vault {m(idle)} ({idle / total:.1%}) | "
              f"allocated via adapters {m(allocated)} | liquidity adapter set: {int(liq, 16) != 0}")
    print(f"\nIdle RLUSD in the two vaults: {m(idle_total)} = {idle_total / supply:.1%} of Ethereum supply\n")

    for name, addr in OTHER_VENUES.items():
        bal = rl.functions.balanceOf(Web3.to_checksum_address(addr)).call(block_identifier=block["number"])
        print(f"{name:<26} {m(bal):>9}  ({bal / supply:.2%})")


if __name__ == "__main__":
    main()
