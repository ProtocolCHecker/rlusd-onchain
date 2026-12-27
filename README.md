# RLUSD on Ethereum: where the supply actually sits

A small on-chain study of Ripple USD (RLUSD) on Ethereum: supply growth, holder concentration, and how much of it is deployed in DeFi versus parked. Dune SQL for the dashboard, plus Python scripts that recompute every headline number straight from an Ethereum RPC.

*Florian Bargues · data as of block 26,717,884 (26 Dec 2026, 23:45 UTC)*

## Findings

**1. Supply on Ethereum tripled in about four months.**
`totalSupply()` went from 761.8M (13 Aug 2026) to **2,441.4M** (26 Dec 2026). [`idle_history_2026-12-27.csv`](idle_history_2026-12-27.csv)

**2. Ownership is concentrated.**
There are about 13,700 holders, and the **top 10 hold ~75%** of the supply. The 25 largest are mostly EOAs (plain wallets, unlabelled here) and a few DeFi contracts.
Holder ranks are from Ethplorer's API. Each address was then checked: `eth_getCode` to separate contracts from wallets, and Sourcify for the contract names. [`queries/02_top_holders_labeled.sql`](queries/02_top_holders_labeled.sql)

**3. The largest holder is a Morpho Vault V2, and most of it is idle.**
*Sentora x Spark RLUSD* (`sxsRLUSD`, [`0xfc8c…6e22`](https://etherscan.io/address/0xfc8c624b6080a0a780583799f2a862de936f6e22)):
- Total assets: **500.0M**.
- **463.7M (92.7%) sits on the vault contract.** In a Vault V2, deposits stay idle on the vault until the allocator moves them to an adapter.
- Only 36.3M is allocated through its single adapter. No liquidity adapter is set.
- **99.999% of its shares are held by Spark's ALMProxy** ([`0x1601…347e`](https://etherscan.io/address/0x1601843c5e9bc251a3272907010afa41fa18347e)). This is Sky/Spark liquidity routed through a vault branded and curated as Sentora's.
- The idle share has stayed between ~90% and ~99% since the vault was funded: 250M by late September, ~480–500M from late October.

**4. Two Sentora vaults together hold 579.6M of idle RLUSD.**
That is **23.7% of all RLUSD on Ethereum**. The second vault:
- *Sentora RLUSD Main* (`senRLUSDv2`, [`0x6dc5…e6bf`](https://etherscan.io/address/0x6dc58a0fdfc8d694e571dc59b9a52eeea780e6bf)) holds 273.6M in total assets.
- 115.9M of it (42.3%) is idle and 157.8M is allocated.
- Its total assets fell from ~440M (late October) to 274M. Over the same period its idle balance rose from ~22M to ~116M.

**5. Other DeFi venues hold little directly:**

| Venue | RLUSD held | Share of supply |
|---|---|---|
| Spark ALMProxy | 46.4M | 1.9% |
| Uniswap v4 PoolManager | 31.6M | 1.3% |
| Morpho Blue | 22.5M | 0.9% |

### What this means, and what it doesn't
- Idle does not mean wrong. It can be a deliberate liquidity buffer, capital waiting for market caps, or a setup where Spark wants instant withdrawals.
- But it matters for anyone reading RLUSD "TVL in DeFi". **About a quarter of Ethereum RLUSD counted in vaults is not lent out.** Its yield depends on the small allocated slice.
- **Questions worth asking:**
  - What is the target allocation for `sxsRLUSD`?
  - Why is no liquidity adapter set?
  - Where does the 36.3M go?

## Repository

| File | What it does |
|---|---|
| `queries/01_supply_daily.sql` | Daily mints, burns and supply rebuilt from `erc20_ethereum.evt_Transfer` |
| `queries/02_top_holders_labeled.sql` | Balances from transfers, top 25 with `labels.addresses`, share and cumulative share |
| `queries/03_sentora_vaults_idle.sql` | Daily idle RLUSD on each Sentora vault (RLUSD balance of the vault contract) |
| `queries/04_activity_daily.sql` | Daily transfers, volume, senders and receivers (mints and burns excluded) |
| `scripts/snapshot.py` | RPC snapshot: supply, vault total assets, idle vs allocated, other venues ([output](snapshot_2026-12-27.txt)) |
| `scripts/idle_history.py` | The same vault numbers at past blocks (archive RPC), every 15 days |

Each query has a check against the RPC numbers above. For example, the latest `supply` in query 01 must equal `totalSupply()`, and the latest `idle_rlusd` in query 03 must equal `balanceOf(vault)`.

## Method notes
- RLUSD on Ethereum: [`0x8292Bb45bf1Ee4d140127049757C2E0fF06317eD`](https://etherscan.io/token/0x8292Bb45bf1Ee4d140127049757C2E0fF06317eD), 18 decimals. RLUSD also lives on the XRP Ledger. That supply is out of scope here.
- "Idle" means the vault contract's own RLUSD balance. "Allocated" is the sum of `realAssets()` over the vault's adapters. Together they match `totalAssets()` within rounding.
- The SQL is written for DuneSQL (Trino). The figures in this README come from the Python scripts, which read the chain directly.
- `nan` in the history CSV marks calls the free archive RPC rate-limited.

```bash
pip install web3
python scripts/snapshot.py                         # any Ethereum RPC as first argument
python scripts/idle_history.py https://eth.drpc.org 180 15
```
