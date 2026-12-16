select
    block_date,
    round(avg(gas_cost_usd), 2)          as avg_gas_cost_usd,
    round(max(gas_cost_usd), 2)          as max_gas_cost_usd,
    round(sum(settled_gas_cost_usd), 2)  as total_gas_cost_usd,
    round(avg(fee_usd), 2)               as avg_fee_usd
from {{ ref('int_batch_accounting') }}
group by 1
order by 1
