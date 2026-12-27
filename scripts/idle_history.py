"""Idle RLUSD in the two Sentora Vault V2s over time (needs an archive RPC).
Usage: python scripts/idle_history.py [RPC_URL] [days=90] [step_days=7]"""
import sys
from datetime import datetime, timezone
import time
from web3 import Web3


def retry(fn, tries=6):
    """Free archive RPCs rate-limit: back off and retry."""
    for k in range(tries):
        try:
            out = fn()
            time.sleep(0.8)
            return out
        except Exception:
            if k == tries - 1:
                raise
            time.sleep(3 * (k + 1))

RPC = sys.argv[1] if len(sys.argv) > 1 else "https://ethereum-rpc.publicnode.com"
DAYS = int(sys.argv[2]) if len(sys.argv) > 2 else 90
STEP = int(sys.argv[3]) if len(sys.argv) > 3 else 7
RLUSD = "0x8292Bb45bf1Ee4d140127049757C2E0fF06317eD"
VAULTS = {"sxsRLUSD": "0xfc8c624b6080a0a780583799f2a862de936f6e22", "senRLUSDv2": "0x6dc58a0fdfc8d694e571dc59b9a52eeea780e6bf"}
ABI = [{"name": n, "inputs": i, "outputs": [{"type": "uint256"}], "stateMutability": "view", "type": "function"}
       for n, i in [("totalSupply", []), ("balanceOf", [{"type": "address"}]), ("totalAssets", [])]]

w3 = Web3(Web3.HTTPProvider(RPC, request_kwargs={"timeout": 30}))
head = retry(lambda: w3.eth.block_number)
rl = w3.eth.contract(address=Web3.to_checksum_address(RLUSD), abi=ABI)
print("date,block,rlusd_supply_M," + ",".join(f"{k}_assets_M,{k}_idle_M" for k in VAULTS))
for d in range(0, DAYS + 1, STEP):
    b = head - d * 7200
    ts = datetime.fromtimestamp(retry(lambda: w3.eth.get_block(b))["timestamp"], tz=timezone.utc).strftime("%Y-%m-%d")
    row = [ts, str(b), f"{retry(lambda: rl.functions.totalSupply().call(block_identifier=b)) / 1e24:.1f}"]
    for addr in VAULTS.values():
        v = w3.eth.contract(address=Web3.to_checksum_address(addr), abi=ABI)
        try:
            ta = retry(lambda: v.functions.totalAssets().call(block_identifier=b), 2) / 1e24
        except Exception:
            ta = float("nan")
        row += [f"{ta:.1f}", f"{retry(lambda: rl.functions.balanceOf(v.address).call(block_identifier=b)) / 1e24:.1f}"]
    print(",".join(row), flush=True)
