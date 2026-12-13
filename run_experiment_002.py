"""Experiment 002: multi-year daily history, IS/OOS split, momentum parameter
and fee sensitivity. Question: does momentum have edge after costs?
Paper only."""
import json, os, sys, time, urllib.request, datetime
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))
from core import backtest, strat_momentum, STRATEGIES

def fetch_daily(product, years=4):
    end = int(time.time()); start = end - years*365*86400
    rows = {}
    cur = start
    while cur < end:
        chunk_end = min(cur + 299*86400, end)
        s = datetime.datetime.utcfromtimestamp(cur).isoformat()
        e = datetime.datetime.utcfromtimestamp(chunk_end).isoformat()
        url = (f"https://api.exchange.coinbase.com/products/{product}/candles"
               f"?granularity=86400&start={s}&end={e}")
        req = urllib.request.Request(url, headers={"User-Agent": "alpha-hunter-research/1.0"})
        with urllib.request.urlopen(req, timeout=20) as r:
            for t, lo, hi, o, c, v in json.load(r):
                rows[int(t)] = {"ts": int(t), "low": lo, "high": hi,
                                "open": o, "close": c, "volume": v}
        cur = chunk_end + 86400
        time.sleep(0.3)
    return [rows[k] for k in sorted(rows)]

def main():
    out = {"experiment": "002", "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "question": "Does momentum have edge after costs? IS/OOS + fee sensitivity",
           "products": {}}
    for sym in ["BTC-USD", "ETH-USD", "SOL-USD"]:
        candles = fetch_daily(sym)
        split = int(len(candles) * 0.7)
        is_data, oos_data = candles[:split], candles[split-60:]  # 60-bar warmup overlap
        print(sym, len(candles), "daily bars",
              time.strftime("%Y-%m-%d", time.gmtime(candles[0]["ts"])),
              "->", time.strftime("%Y-%m-%d", time.gmtime(candles[-1]["ts"])),
              "| OOS from", time.strftime("%Y-%m-%d", time.gmtime(candles[split]["ts"])))
        bh_is = (is_data[-1]["close"]/is_data[60]["close"]-1)*100
        bh_oos = (oos_data[-1]["close"]/oos_data[60]["close"]-1)*100
        entry = {"bars": len(candles), "buy_hold_is_pct": round(bh_is,2),
                 "buy_hold_oos_pct": round(bh_oos,2), "momentum_params": {},
                 "all_strategies_oos": {}}
        for fast, slow in [(10,30),(20,50),(50,200)]:
            fn = lambda c, f=fast, s=slow: strat_momentum(c, f, s)
            r_is = backtest(f"Mom{fast}/{slow}", fn, is_data, warmup=210)
            r_oos = backtest(f"Mom{fast}/{slow}", fn, oos_data, warmup=60)
            entry["momentum_params"][f"{fast}/{slow}"] = {
                "is_net_pct": r_is["net_return_pct"], "is_dd_pct": r_is["max_drawdown_pct"],
                "oos_net_pct": r_oos["net_return_pct"], "oos_dd_pct": r_oos["max_drawdown_pct"],
                "oos_trades": r_oos["trades"], "oos_fees": r_oos["fees_paid"]}
            print(" ", fast, slow, entry["momentum_params"][f"{fast}/{slow}"])
        # fee sensitivity on 20/50 OOS
        fn = lambda c: strat_momentum(c, 20, 50)
        entry["fee_sensitivity_oos_mom20_50"] = {}
        for fee in [0.0, 0.001, 0.004, 0.006]:
            r = backtest("Mom20/50", fn, oos_data, fee_rate=fee, warmup=60)
            entry["fee_sensitivity_oos_mom20_50"][str(fee)] = r["net_return_pct"]
        for name, sfn in STRATEGIES.items():
            r = backtest(name, sfn, oos_data, warmup=60)
            entry["all_strategies_oos"][name] = {
                "net_pct": r["net_return_pct"], "dd_pct": r["max_drawdown_pct"],
                "trades": r["trades"], "fees": r["fees_paid"], "halted": r["halted"]}
        out["products"][sym] = entry
    with open("reports/EXPERIMENT_002_RESULTS.json", "w") as f:
        json.dump(out, f, indent=2)
    print("written reports/EXPERIMENT_002_RESULTS.json")

if __name__ == "__main__":
    main()
