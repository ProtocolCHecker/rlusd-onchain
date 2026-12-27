-- How much RLUSD sits idle inside the two largest Morpho Vault V2s (curated by Sentora).
-- A Vault V2 holds un-allocated deposits on the vault contract itself; allocated assets
-- move to its adapter. So RLUSD balance of the vault contract = idle liquidity.
-- Daily idle balance per vault, rebuilt from Transfer events.
WITH vaults (vault, name) AS (
    VALUES
        (0xfc8c624b6080a0a780583799f2a862de936f6e22, 'Sentora x Spark RLUSD (sxsRLUSD)'),
        (0x6dc58a0fdfc8d694e571dc59b9a52eeea780e6bf, 'Sentora RLUSD Main (senRLUSDv2)')
),
moves AS (
    SELECT date_trunc('day', t.evt_block_time) AS day, v.name,
           SUM(CASE WHEN t."to" = v.vault THEN CAST(t.value AS DOUBLE) ELSE -CAST(t.value AS DOUBLE) END) / 1e18 AS net_in
    FROM erc20_ethereum.evt_Transfer t
    JOIN vaults v ON t."to" = v.vault OR t."from" = v.vault
    WHERE t.contract_address = 0x8292Bb45bf1Ee4d140127049757C2E0fF06317eD
    GROUP BY 1, 2
)
SELECT day, name,
       net_in,
       SUM(net_in) OVER (PARTITION BY name ORDER BY day) AS idle_rlusd
FROM moves
ORDER BY day DESC, name
