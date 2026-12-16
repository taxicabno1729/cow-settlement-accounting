with bids as (
    select
        solver,
        count(*)                          as auction_bids,
        count(distinct batch_id)          as batches_bid_on,
        avg(bid_surplus_usd)              as avg_bid_surplus_usd
    from {{ ref('stg_auction_bids') }}
    group by 1
),

wins as (
    select
        solver,
        count(*)                                                      as wins,
        sum(case when status = 'settled' then 1 else 0 end)           as settled_wins,
        sum(surplus_usd)                                              as total_surplus_usd,
        sum(volume_usd)                                               as total_volume_usd,
        sum(settled_gas_cost_usd)                                     as total_gas_cost_usd
    from {{ ref('int_batch_accounting') }}
    group by 1
)

select
    b.solver,
    b.auction_bids,
    b.batches_bid_on,
    b.avg_bid_surplus_usd,
    coalesce(w.wins, 0)            as wins,
    coalesce(w.settled_wins, 0)    as settled_wins,
    round(coalesce(w.settled_wins, 0) * 1.0 / b.auction_bids, 4) as win_rate,
    coalesce(w.total_surplus_usd, 0) as total_surplus_usd,
    coalesce(w.total_volume_usd, 0)  as total_volume_usd,
    coalesce(w.total_gas_cost_usd, 0) as total_gas_cost_usd
from bids b
left join wins w
    on b.solver = w.solver
