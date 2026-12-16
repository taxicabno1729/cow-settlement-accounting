select
    batch_id,
    solver,
    cast(bid_surplus_usd as double) as bid_surplus_usd,
    cast(auction_start as timestamp) as auction_start,
    cast(auction_end as timestamp)   as auction_end
from {{ ref('raw_auction_bids') }}
