-- Alert rules over the settlement accounting marts.
-- Each rule compares a daily/solver metric against a baseline and emits a row
-- only when the threshold trips. This is the shape a Grafana/Prometheus exporter
-- or a Dune query would consume.

with daily as (
    select
        block_date,
        count(*)                                                        as batches,
        sum(case when status <> 'settled' then 1 else 0 end)            as failed_batches,
        avg(gas_cost_usd)                                               as avg_gas_cost_usd
    from {{ ref('int_batch_accounting') }}
    group by 1
),

baseline as (
    select
        avg(failed_batches * 1.0 / batches) as mean_fail_rate,
        median(avg_gas_cost_usd)            as median_gas_cost_usd
    from daily
),

failed_spike as (
    select
        'failed_settlement_spike' as rule,
        cast(d.block_date as varchar) as entity,
        round(d.failed_batches * 1.0 / d.batches, 4) as metric_value,
        round(b.mean_fail_rate, 4) as baseline_value
    from daily d, baseline b
    where d.failed_batches * 1.0 / d.batches > 0.15
),

cost_spike as (
    select
        'settlement_cost_spike' as rule,
        cast(d.block_date as varchar) as entity,
        round(d.avg_gas_cost_usd, 4) as metric_value,
        round(b.median_gas_cost_usd, 4) as baseline_value
    from daily d, baseline b
    where d.avg_gas_cost_usd > 2.0 * b.median_gas_cost_usd
),

win_rate_collapse as (
    select
        'solver_win_rate_collapse' as rule,
        solver as entity,
        win_rate as metric_value,
        0.05 as baseline_value
    from {{ ref('mart_solver_leaderboard') }}
    where auction_bids >= 10
      and win_rate < 0.05
)

select * from failed_spike
union all
select * from cost_spike
union all
select * from win_rate_collapse
