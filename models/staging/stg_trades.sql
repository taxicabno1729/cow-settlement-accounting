select
    cast(trade_id as integer)          as trade_id,
    batch_id,
    sell_token,
    buy_token,
    cast(buy_amount_usd as double)     as buy_amount_usd,
    cast(surplus_usd as double)        as surplus_usd,
    order_uid
from {{ ref('raw_trades') }}
