-- RLUSD on Ethereum: current balances from Transfer events, top 25 holders with labels,
-- share of supply and cumulative share (concentration).
WITH moves AS (
    SELECT "to" AS holder, CAST(value AS DOUBLE) / 1e18 AS amount
    FROM erc20_ethereum.evt_Transfer
    WHERE contract_address = 0x8292Bb45bf1Ee4d140127049757C2E0fF06317eD
    UNION ALL
    SELECT "from" AS holder, -CAST(value AS DOUBLE) / 1e18 AS amount
    FROM erc20_ethereum.evt_Transfer
    WHERE contract_address = 0x8292Bb45bf1Ee4d140127049757C2E0fF06317eD
),
balances AS (
    SELECT holder, SUM(amount) AS balance
    FROM moves
    WHERE holder <> 0x0000000000000000000000000000000000000000
    GROUP BY 1
    HAVING SUM(amount) > 0.000001
),
labelled AS (
    SELECT b.holder, b.balance,
           array_join(array_agg(DISTINCT l.name) FILTER (WHERE l.name IS NOT NULL), ' | ') AS labels
    FROM balances b
    LEFT JOIN labels.addresses l
        ON l.address = b.holder AND l.blockchain = 'ethereum'
    GROUP BY 1, 2
)
SELECT
    holder,
    labels,
    balance,
    balance / SUM(balance) OVER ()                                         AS share,
    SUM(balance) OVER (ORDER BY balance DESC) / SUM(balance) OVER ()       AS cumulative_share,
    COUNT(*) OVER ()                                                       AS holders
FROM labelled
ORDER BY balance DESC
LIMIT 25
