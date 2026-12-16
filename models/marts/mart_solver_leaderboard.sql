select
    solver,
    auction_bids,
    wins,
    settled_wins,
    win_rate,
    total_surplus_usd,
    round(total_surplus_usd / nullif(settled_wins, 0), 2) as avg_surplus_per_win,
    total_volume_usd,
    total_gas_cost_usd,
    round(total_gas_cost_usd / nullif(total_surplus_usd, 0), 4) as gas_cost_to_surplus
from {{ ref('int_solver_performance') }}
order by total_surplus_usd desc
