with shares as (
    select
        solver,
        total_surplus_usd,
        total_surplus_usd / sum(total_surplus_usd) over () as surplus_share
    from {{ ref('mart_solver_leaderboard') }}
)

select
    count(*)                                   as n_solvers,
    round(sum(surplus_share * surplus_share), 4) as hhi,
    round(max(surplus_share), 4)               as top1_share
from shares
