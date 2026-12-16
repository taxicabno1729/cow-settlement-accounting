select
    batch_id,
    tx_hash,
    solver,
    cast(block_time as timestamp) as block_time,
    cast(block_date as date)     as block_date,
    chain,
    status,
    cast(gas_cost_usd as double) as gas_cost_usd,
    cast(fee_usd as double)      as fee_usd
from {{ ref('raw_settlements') }}
