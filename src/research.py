"""Research statistics: metrics, Monte Carlo, bootstrap, regime, cost stress.
All functions operate on trade-return or daily-return series (decimals)."""
import math, random, statistics as st

def metrics(returns, periods_per_year=365):
    if not returns: return {}
    eq, curve = 1.0, []
    for r in returns:
        eq *= (1+r); curve.append(eq)
    peak, dd, dd_dur, cur_dur, ulcer = curve[0], 0, 0, 0, []
    for v in curve:
        if v >= peak: peak, cur_dur = v, 0
        else: cur_dur += 1
        dd = max(dd, (peak-v)/peak); dd_dur = max(dd_dur, cur_dur)
        ulcer.append(((peak-v)/peak*100)**2)
    mean = st.mean(returns); sd = st.pstdev(returns) if len(returns) > 1 else 0
    downside = [min(0, r) for r in returns]
    dsd = math.sqrt(sum(d*d for d in downside)/len(returns)) if returns else 0
    years = len(returns)/periods_per_year
    cagr = curve[-1]**(1/years)-1 if years > 0 and curve[-1] > 0 else 0
    wins = [r for r in returns if r > 0]; losses = [r for r in returns if r < 0]
    return {
        "net_return_pct": round((curve[-1]-1)*100, 2),
        "cagr_pct": round(cagr*100, 2),
        "max_drawdown_pct": round(dd*100, 2),
        "drawdown_duration_periods": dd_dur,
        "ulcer_index": round(math.sqrt(st.mean(ulcer)), 2),
        "sharpe": round(mean/sd*math.sqrt(periods_per_year), 3) if sd else 0,
        "sortino": round(mean/dsd*math.sqrt(periods_per_year), 3) if dsd else 0,
        "calmar": round(cagr/dd, 3) if dd else 0,
        "win_rate_pct": round(len(wins)/len(returns)*100, 2),
        "avg_win_pct": round(st.mean(wins)*100, 3) if wins else 0,
        "avg_loss_pct": round(st.mean(losses)*100, 3) if losses else 0,
        "expectancy_pct": round(mean*100, 4),
        "profit_factor": round(sum(wins)/abs(sum(losses)), 3) if losses and sum(losses) else None,
        "median_pct": round(st.median(returns)*100, 4),
        "n": len(returns),
    }

def monte_carlo(trade_returns, paths=10000, ruin_dd=0.20, seed=42):
    """Shuffle trade sequence; equity in R-like multiplicative terms from 1.0."""
    rng = random.Random(seed)
    finals, maxdds, ruined, losing = [], [], 0, 0
    longest_streaks = []
    for _ in range(paths):
        seq = trade_returns[:]; rng.shuffle(seq)
        eq, peak, dd, streak, longest = 1.0, 1.0, 0, 0, 0
        for r in seq:
            eq *= (1+r); peak = max(peak, eq); dd = max(dd, (peak-eq)/peak)
            streak = streak+1 if r < 0 else 0; longest = max(longest, streak)
        finals.append(eq); maxdds.append(dd); longest_streaks.append(longest)
        ruined += 1 if dd >= ruin_dd else 0
        losing += 1 if eq < 1 else 0
    def pct(xs, q): return round(sorted(xs)[int(q*(len(xs)-1))], 4)
    return {"paths": paths, "median_ending_equity": pct(finals, .5),
            "p5": pct(finals, .05), "p25": pct(finals, .25),
            "p75": pct(finals, .75), "p95": pct(finals, .95),
            "median_max_dd_pct": round(pct(maxdds, .5)*100, 2),
            "p95_max_dd_pct": round(pct(maxdds, .95)*100, 2),
            "risk_of_ruin_pct": round(ruined/paths*100, 2),
            "prob_losing_pct": round(losing/paths*100, 2),
            "median_longest_losing_streak": pct(longest_streaks, .5)}

def bootstrap_ci(returns, stat="mean", samples=5000, seed=42):
    rng = random.Random(seed); n = len(returns); vals = []
    for _ in range(samples):
        draw = [returns[rng.randrange(n)] for _ in range(n)]
        if stat == "mean": vals.append(st.mean(draw))
        elif stat == "sharpe":
            sd = st.pstdev(draw); vals.append(st.mean(draw)/sd*math.sqrt(365) if sd else 0)
    vals.sort()
    lo, hi = vals[int(.025*samples)], vals[int(.975*samples)]
    return {"stat": stat, "ci95_low": round(lo, 6), "ci95_high": round(hi, 6),
            "zero_in_ci": lo <= 0 <= hi}

def regime_labels(candles):
    """Bull/bear by SMA50/200, vol by 30d realized vol tercile-ish fixed bands."""
    closes = [c["close"] for c in candles]; labels = []
    for i in range(len(closes)):
        if i < 200: labels.append("UNKNOWN"); continue
        sma50 = st.mean(closes[i-49:i+1]); sma200 = st.mean(closes[i-199:i+1])
        rets = [closes[j]/closes[j-1]-1 for j in range(i-29, i+1)]
        vol = st.pstdev(rets)*math.sqrt(365)
        trend = "BULL" if sma50 > sma200 else "BEAR"
        v = "HIGHVOL" if vol > 0.8 else ("LOWVOL" if vol < 0.4 else "MIDVOL")
        labels.append(f"{trend}_{v}")
    return labels

def regime_matrix(strategy_returns, labels):
    out = {}
    for r, lab in zip(strategy_returns, labels):
        out.setdefault(lab, []).append(r)
    return {k: {"n": len(v), "mean_pct": round(st.mean(v)*100, 4),
                "total_pct": round((math.prod(1+x for x in v)-1)*100, 2)}
            for k, v in sorted(out.items()) if k != "UNKNOWN"}

def turnover_efficiency(gross_profit, total_cost, turnover):
    return {"net_per_turnover": round((gross_profit-total_cost)/turnover, 6) if turnover else None,
            "alpha_cost_ratio": round(gross_profit/total_cost, 3) if total_cost else None,
            "reject_if_ratio_near_1": bool(total_cost and gross_profit/total_cost < 1.5)}
