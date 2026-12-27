-- RLUSD on Ethereum: daily transfer count, volume and active addresses
-- (mints and burns excluded so the volume is holder-to-holder movement).
SELECT
    date_trunc('day', evt_block_time)                         AS day,
    COUNT(*)                                                  AS transfers,
    SUM(CAST(value AS DOUBLE)) / 1e18                         AS volume_rlusd,
    COUNT(DISTINCT "from")                                    AS senders,
    COUNT(DISTINCT "to")                                      AS receivers
FROM erc20_ethereum.evt_Transfer
WHERE contract_address = 0x8292Bb45bf1Ee4d140127049757C2E0fF06317eD
  AND "from" <> 0x0000000000000000000000000000000000000000
  AND "to"   <> 0x0000000000000000000000000000000000000000
GROUP BY 1
ORDER BY 1 DESC
