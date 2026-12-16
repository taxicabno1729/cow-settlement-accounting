-- Protocol fee must never exceed the traded volume it is taken from.
select *
from {{ ref('int_batch_accounting') }}
where fee_usd > volume_usd
