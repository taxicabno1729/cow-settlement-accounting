-- A batch cannot have negative surplus.
select *
from {{ ref('int_batch_accounting') }}
where surplus_usd < 0
