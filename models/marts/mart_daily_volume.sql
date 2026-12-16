select
    block_date,
    count(*)                                          as batches,
    sum(case when status = 'settled' then 1 else 0 end) as settled_batches,
    round(sum(volume_usd), 2)                         as volume_usd,
    round(sum(surplus_usd), 2)                        as surplus_usd,
    round(sum(settled_gas_cost_usd), 2)               as gas_cost_usd
from {{ ref('int_batch_accounting') }}
group by 1
order by 1
