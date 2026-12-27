-- RLUSD (Ripple USD) on Ethereum: daily mints, burns and supply, rebuilt from Transfer events.
-- Check: the latest `supply` should match totalSupply() on-chain
-- (2,441,420,977.95 RLUSD at block 26,717,875, 27 Dec 2026).
WITH flows AS (
    SELECT
        date_trunc('day', evt_block_time) AS day,
        SUM(CASE WHEN "from" = 0x0000000000000000000000000000000000000000 THEN CAST(value AS DOUBLE) ELSE 0 END) / 1e18 AS minted,
        SUM(CASE WHEN "to"   = 0x0000000000000000000000000000000000000000 THEN CAST(value AS DOUBLE) ELSE 0 END) / 1e18 AS burned
    FROM erc20_ethereum.evt_Transfer
    WHERE contract_address = 0x8292Bb45bf1Ee4d140127049757C2E0fF06317eD
    GROUP BY 1
)
SELECT
    day,
    minted,
    -burned                                   AS burned,
    minted - burned                           AS net_issuance,
    SUM(minted - burned) OVER (ORDER BY day)  AS supply
FROM flows
ORDER BY day DESC
