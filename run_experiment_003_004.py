"""Experiment 003: relative-strength rotation + vol targeting + walk-forward.
Experiment 004: pairs spread z-score (long-only) + ML direction model walk-forward.
Paper only, daily bars, fees 0.60% + 0.05% slippage per trade leg."""
import json, math, os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))
sys.path.insert(0, os.path.dirname(__file__))
from run_experiment_002 import fetch_daily
from core import sma, stdev, rsi

FEE = 0.0065  # fee+slippage per leg

def load():
    data = {s: fetch_daily(s) for s in ["BTC-USD", "ETH-USD", "SOL-USD"]}
    n = min(len(v) for v in data.values())
    return {s: v[-n:] for s, v in data.items()}, n

def rs_rotation(data, n, lookback=30, rebalance=7, vol_target=None, trend_filter=True):
    syms = list(data)
    cash, holding, units, fees, trades = 800.0, None, 0.0, 0.0, 0
    curve = []
    for i in range(60, n):
        price = {s: data[s][i]["close"] for s in syms}
        if (i - 60) % rebalance == 0:
            scores = {}
            for s in syms:
                c = [x["close"] for x in data[s][:i+1]]
                mom = c[-1]/c[-lookback-1] - 1
                trend_ok = (not trend_filter) or (sma(c, 10) > sma(c, 30))
                scores[s] = mom if trend_ok else -9
            best = max(scores, key=scores.get)
            target = best if scores[best] > 0 else None
            if target != holding:
                if holding:
                    gross = units * price[holding]; fee = gross * FEE
                    cash += gross - fee; fees += fee; trades += 1
                    holding, units = None, 0.0
                if target:
                    alloc = cash
                    if vol_target:
                        rets = [data[target][j]["close"]/data[target][j-1]["close"]-1
                                for j in range(i-29, i+1)]
                        vol = stdev(rets) * math.sqrt(365)
                        alloc = cash * min(1.0, vol_target / vol) if vol > 0 else cash
                    fee = alloc * FEE
                    units = (alloc - fee) / price[target]
                    cash -= alloc; fees += fee; trades += 1
                    holding = target
        eq = cash + (units * price[holding] if holding else 0)
        curve.append(eq)
    peak, dd = curve[0], 0
    for v in curve:
        peak = max(peak, v); dd = max(dd, (peak-v)/peak)
    return {"net_pct": round((curve[-1]/800-1)*100, 2), "dd_pct": round(dd*100, 2),
            "trades": trades, "fees": round(fees, 2)}

def walk_forward(data, n, fn, folds=4):
    seg = (n - 60) // folds
    out = []
    for f in range(folds):
        start, end = 60 + f*seg, 60 + (f+1)*seg
        sub = {s: v[:end] for s, v in data.items()}
        # run only counts from start: approximate by slicing with warmup
        sub2 = {s: v[start-60:end] for s, v in data.items()}
        out.append(fn(sub2, end-start+60))
    return out

def pairs_zscore(data, n, window=30, entry=-2.0, exit_z=0.0):
    """Long the laggard of BTC/ETH spread when z very negative; exit at mean. Long-only."""
    a = [x["close"] for x in data["ETH-USD"]]
    b = [x["close"] for x in data["BTC-USD"]]
    ratio = [x/y for x, y in zip(a, b)]
    cash, units, fees, trades, holding = 800.0, 0.0, 0.0, 0, False
    curve = []
    for i in range(60, n):
        w = ratio[i-window:i]
        m, sd = sum(w)/window, stdev(w)
        z = (ratio[i]-m)/sd if sd else 0
        if not holding and z < entry:
            alloc = cash * 0.25  # risk-budget style partial allocation
            fee = alloc * FEE; units = (alloc-fee)/a[i]; cash -= alloc
            fees += fee; trades += 1; holding = True
        elif holding and z > exit_z:
            gross = units * a[i]; fee = gross * FEE
            cash += gross - fee; fees += fee; trades += 1
            units, holding = 0.0, False
        curve.append(cash + units * a[i])
    peak, dd = curve[0], 0
    for v in curve:
        peak = max(peak, v); dd = max(dd, (peak-v)/peak)
    return {"net_pct": round((curve[-1]/800-1)*100, 2), "dd_pct": round(dd*100, 2),
            "trades": trades, "fees": round(fees, 2)}

def ml_direction(data, n, sym="BTC-USD"):
    """Logistic regression (numpy-free, gradient descent) on lagged features,
    expanding-window walk-forward, refit every 90 days, trade long if p>0.55."""
    c = [x["close"] for x in data[sym]]
    def feats(i):
        return [1.0, c[i]/c[i-1]-1, c[i]/c[i-5]-1, c[i]/c[i-20]-1,
                (rsi(c[:i+1])-50)/50, stdev([c[j]/c[j-1]-1 for j in range(i-19, i+1)])]
    cash, units, fees, trades, holding = 800.0, 0.0, 0.0, 0, False
    curve, correct, total = [], 0, 0
    w = [0.0]*6
    for i in range(300, n-1):
        if (i-300) % 90 == 0:  # refit on all past data only
            w = [0.0]*6
            for epoch in range(200):
                grad = [0.0]*6
                for j in range(60, i):
                    x = feats(j); y = 1.0 if c[j+1] > c[j] else 0.0
                    p = 1/(1+math.exp(-sum(wi*xi for wi, xi in zip(w, x))))
                    for k in range(6): grad[k] += (p-y)*x[k]
                for k in range(6): w[k] -= 0.5 * grad[k] / max(1, i-60)
        x = feats(i)
        p = 1/(1+math.exp(-sum(wi*xi for wi, xi in zip(w, x))))
        total += 1; correct += 1 if (p > 0.5) == (c[i+1] > c[i]) else 0
        want = p > 0.55
        if want and not holding:
            alloc = cash * 0.25; fee = alloc*FEE
            units = (alloc-fee)/c[i]; cash -= alloc; fees += fee; trades += 1; holding = True
        elif not want and holding:
            gross = units*c[i]; fee = gross*FEE
            cash += gross-fee; fees += fee; trades += 1; units, holding = 0.0, False
        curve.append(cash + units*c[i])
    peak, dd = curve[0], 0
    for v in curve:
        peak = max(peak, v); dd = max(dd, (peak-v)/peak)
    return {"net_pct": round((curve[-1]/800-1)*100, 2), "dd_pct": round(dd*100, 2),
            "trades": trades, "fees": round(fees, 2),
            "direction_accuracy_pct": round(correct/total*100, 2), "days": total}

def main():
    data, n = load()
    print("bars", n)
    out = {"experiment": "003-004",
           "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    out["rs_rotation_full"] = {}
    for lb in [14, 30, 60]:
        for vt in [None, 0.4]:
            r = rs_rotation(data, n, lookback=lb, vol_target=vt)
            out["rs_rotation_full"][f"lb{lb}_vt{vt}"] = r
            print("RS", lb, vt, r)
    out["rs_walk_forward_lb30"] = walk_forward(
        data, n, lambda d, m: rs_rotation(d, m, lookback=30))
    print("RS WF", out["rs_walk_forward_lb30"])
    out["pairs_eth_btc"] = pairs_zscore(data, n)
    print("Pairs", out["pairs_eth_btc"])
    out["ml_logistic"] = {s: ml_direction(data, n, s) for s in data}
    print("ML", out["ml_logistic"])
    bh = {s: round((data[s][-1]["close"]/data[s][60]["close"]-1)*100, 2) for s in data}
    out["buy_hold_full_pct"] = bh
    print("BH", bh)
    with open("reports/EXPERIMENT_003_004_RESULTS.json", "w") as f:
        json.dump(out, f, indent=2)

if __name__ == "__main__":
    main()
