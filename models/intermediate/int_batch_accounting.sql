with trades as (
    select
        batch_id,
        count(*)                 as num_trades,
        sum(buy_amount_usd)      as volume_usd,
        sum(surplus_usd)         as trade_surplus_usd
    from {{ ref('stg_trades') }}
    group by 1
),

settlements as (
    select * from {{ ref('stg_settlements') }}
)

select
    s.batch_id,
    s.tx_hash,
    s.solver,
    s.block_time,
    s.block_date,
    s.status,
    s.gas_cost_usd,
    s.fee_usd,
    coalesce(t.num_trades, 0)        as num_trades,
    coalesce(t.volume_usd, 0)        as volume_usd,
    coalesce(t.trade_surplus_usd, 0) as surplus_usd,
    case when s.status = 'settled' then s.gas_cost_usd else 0.0 end as settled_gas_cost_usd,
    s.gas_cost_usd + s.fee_usd       as total_cost_usd
from settlements s
left join trades t
    on s.batch_id = t.batch_id
