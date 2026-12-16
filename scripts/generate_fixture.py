#!/usr/bin/env python3
"""Generate a deterministic CoW-style settlement fixture (seeds/*.csv).

This is SYNTHETIC data shaped like CoW Protocol's settlement/auction model — it
is not pulled from mainnet. The point is a committed, offline fixture that the
dbt models and tests can run against in CI.

    python3 scripts/generate_fixture.py
"""
from __future__ import annotations

import csv
import random
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SEEDS = ROOT / "seeds"
SEEDS.mkdir(exist_ok=True)

SOLVERS = [f"solver_{i:02d}" for i in range(1, 21)]
# concentrated skill: solver_01 wins often, later solvers rarely
WEIGHTS = [0.22, 0.16, 0.12, 0.09, 0.07, 0.06, 0.05, 0.04, 0.03, 0.03,
           0.02, 0.02, 0.02, 0.01, 0.01, 0.01, 0.01, 0.01, 0.01, 0.01]
START = date(2026, 9, 1)
DAYS = 60
BATCHES = 400
TOKENS = ["WETH", "USDC", "WBTC", "DAI", "USDT", "COW"]


def main() -> int:
    rng = random.Random(16)

    settlements, trades, bids = [], [], []
    trade_id = 0

    for b in range(1, BATCHES + 1):
        batch_id = f"0x{b:064x}"
        day = START + timedelta(days=rng.randint(0, DAYS - 1))
        ts = datetime(day.year, day.month, day.day,
                      rng.randint(0, 23), rng.randint(0, 59), rng.randint(0, 59))
        # status distribution: ~92% settled, 5% failed, 3% reverted
        r = rng.random()
        status = "settled" if r < 0.92 else ("failed" if r < 0.97 else "reverted")

        winner = rng.choices(SOLVERS, weights=WEIGHTS, k=1)[0]
        n_trades = rng.randint(1, 4)
        gas = round(rng.uniform(6.0, 45.0), 2)
        batch_volume = 0.0
        batch_surplus = 0.0

        for _ in range(n_trades):
            trade_id += 1
            vol = round(rng.choice([rng.uniform(200, 2_000),
                                    rng.uniform(2_000, 40_000),
                                    rng.uniform(40_000, 250_000)]), 2)
            surplus = round(vol * rng.uniform(0.0002, 0.02), 2)
            batch_volume += vol
            batch_surplus += surplus
            sell, buy = rng.sample(TOKENS, 2)
            trades.append({
                "trade_id": trade_id,
                "batch_id": batch_id,
                "sell_token": sell,
                "buy_token": buy,
                "buy_amount_usd": vol,
                "surplus_usd": surplus,
                "order_uid": f"ord-{trade_id:05d}",
            })

        fee = round(batch_volume * 0.0001, 2)
        settlements.append({
            "batch_id": batch_id,
            "tx_hash": f"0x{rng.getrandbits(256):064x}",
            "solver": winner,
            "block_time": ts.isoformat(),
            "block_date": day.isoformat(),
            "chain": "ethereum",
            "status": status,
            "gas_cost_usd": gas,
            "fee_usd": fee,
        })

        # auction bids: the winner plus 2-6 other solvers
        participants = {winner}
        others = [s for s in SOLVERS if s != winner]
        participants.update(rng.sample(others, rng.randint(2, 6)))
        for s in sorted(participants):
            bid = batch_surplus * rng.uniform(0.85, 1.15)
            if s != winner:
                bid = batch_surplus * rng.uniform(0.2, 0.95)  # losers bid lower
            bids.append({
                "batch_id": batch_id,
                "solver": s,
                "bid_surplus_usd": round(max(bid, 0.0), 2),
                "auction_start": (ts - timedelta(seconds=12)).isoformat(),
                "auction_end": ts.isoformat(),
            })

    def write(name: str, rows: list[dict]) -> None:
        path = SEEDS / name
        with path.open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
        print(f"wrote {name}: {len(rows)} rows")

    write("raw_settlements.csv", settlements)
    write("raw_trades.csv", trades)
    write("raw_auction_bids.csv", bids)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
