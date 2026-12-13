"""Experiment 001: fetch public Coinbase candles, backtest first strategy batch,
write reports/EXPERIMENT_001_RESULTS.json. Paper only, no credentials, no live orders."""
import json, os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))
from core import fetch_candles, STRATEGIES, backtest

PRODUCTS = ["BTC-USD", "ETH-USD", "SOL-USD"]
def main():
    data = {}
    for p in PRODUCTS:
        data[p] = fetch_candles(p, granularity=3600, limit=300)
        print(p, len(data[p]), "hourly candles",
              time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(data[p][0]["ts"])),
              "->", time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(data[p][-1]["ts"])))
    with open("data/candles_snapshot.json", "w") as f:
        json.dump(data, f)
    results = []
    for sym in PRODUCTS:
        for name, fn in STRATEGIES.items():
            r = backtest(f"{name}@{sym}", fn, data[sym])
            r["symbol"] = sym
            results.append(r)
            print(r)
    # benchmarks on BTC
    btc = data["BTC-USD"]
    bh = (btc[-1]["close"] / btc[40]["close"] - 1) * 100
    results.append({"strategy": "Benchmark-01-Cash", "final_equity": 800.0,
                    "net_return_pct": 0.0, "max_drawdown_pct": 0.0, "trades": 0,
                    "fees_paid": 0.0, "symbol": "-"})
    results.append({"strategy": "Benchmark-02-BTC-BuyHold-gross",
                    "final_equity": round(800 * (1 + bh/100), 2),
                    "net_return_pct": round(bh, 3), "max_drawdown_pct": None,
                    "trades": 1, "fees_paid": None, "symbol": "BTC-USD"})
    out = {"generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "data_source": "Coinbase Exchange public API (no auth)",
           "granularity": "1h", "candles_per_product": 300,
           "cost_assumptions": {"taker_fee_rate": 0.006, "slippage": 0.0005,
                                "note": "0.60% = Coinbase Advanced entry-tier taker assumption, verify against account tier"},
           "results": sorted(results, key=lambda r: r["net_return_pct"], reverse=True)}
    with open("reports/EXPERIMENT_001_RESULTS.json", "w") as f:
        json.dump(out, f, indent=2)
    print("written reports/EXPERIMENT_001_RESULTS.json")

if __name__ == "__main__":
    main()
