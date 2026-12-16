-- A settled batch must contain at least one trade (otherwise the join dropped rows).
select *
from {{ ref('int_batch_accounting') }}
where status = 'settled'
  and num_trades = 0
