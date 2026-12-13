"""Autonomous Alpha Hunter V1.0 core: data, strategies, risk, paper engine, backtest.
Paper trading only. No live order code exists in this codebase by design."""
from __future__ import annotations
import json, math, time, urllib.request
from dataclasses import dataclass, field, asdict

COINBASE_PUBLIC = "https://api.exchange.coinbase.com"

def fetch_candles(product="BTC-USD", granularity=3600, limit=300):
    url = f"{COINBASE_PUBLIC}/products/{product}/candles?granularity={granularity}"
    req = urllib.request.Request(url, headers={"User-Agent": "alpha-hunter-research/1.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        raw = json.load(r)
    rows = sorted(raw, key=lambda x: x[0])[-limit:]
    return [{"ts": int(t), "low": lo, "high": hi, "open": o, "close": c, "volume": v}
            for t, lo, hi, o, c, v in rows]

def fetch_products():
    req = urllib.request.Request(f"{COINBASE_PUBLIC}/products",
                                 headers={"User-Agent": "alpha-hunter-research/1.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)

# ---------- features ----------
def sma(xs, n): return sum(xs[-n:]) / n if len(xs) >= n else None
def returns(closes): return [closes[i]/closes[i-1]-1 for i in range(1, len(closes))]
def stdev(xs):
    if len(xs) < 2: return 0.0
    m = sum(xs)/len(xs); return math.sqrt(sum((x-m)**2 for x in xs)/(len(xs)-1))
def rsi(closes, n=14):
    if len(closes) <= n: return 50.0
    gains = losses = 0.0
    for i in range(len(closes)-n, len(closes)):
        d = closes[i]-closes[i-1]
        gains += max(d, 0); losses += max(-d, 0)
    if losses == 0: return 100.0
    rs = (gains/n)/(losses/n); return 100 - 100/(1+rs)

# ---------- strategies: signal in {-1,0,1}, long/flat only (1x spot) ----------
def strat_momentum(candles, fast=10, slow=30):
    c = [x["close"] for x in candles]
    f, s = sma(c, fast), sma(c, slow)
    if f is None or s is None: return 0
    return 1 if f > s else 0

def strat_mean_reversion(candles, n=20, k=2.0):
    c = [x["close"] for x in candles]
    if len(c) < n: return 0
    m, sd = sma(c, n), stdev(c[-n:])
    if sd == 0: return 0
    z = (c[-1]-m)/sd
    return 1 if z < -k else (0 if z > 0 else None)  # None = hold previous

def strat_vol_breakout(candles, n=20):
    if len(candles) < n+1: return 0
    prior = candles[-n-1:-1]
    hi = max(x["high"] for x in prior)
    return 1 if candles[-1]["close"] > hi else 0

def strat_rsi_reversion(candles):
    r = rsi([x["close"] for x in candles])
    return 1 if r < 30 else (0 if r > 55 else None)

STRATEGIES = {
    "Alpha-01-Momentum": strat_momentum,
    "Alpha-03-MeanReversion": strat_mean_reversion,
    "Alpha-03b-VolBreakout": strat_vol_breakout,
    "Alpha-06-RSI-Proxy": strat_rsi_reversion,
}

# ---------- risk engine (authority above strategies) ----------
@dataclass
class RiskPolicy:
    initial_capital: float = 800.0
    risk_per_trade_pct: float = 0.005      # $4 on $800
    daily_loss_limit_pct: float = 0.03     # $24
    max_drawdown_pct: float = 0.05         # $40
    max_exposure_pct: float = 1.0
    leverage: float = 1.0
    kill_switch: bool = False

@dataclass
class RiskEngine:
    policy: RiskPolicy = field(default_factory=RiskPolicy)
    peak_equity: float = 800.0
    day_start_equity: float = 800.0
    halted: bool = False
    halt_reason: str = ""
    def check(self, equity, proposed_exposure_usd):
        if self.policy.kill_switch: return False, "KILL_SWITCH"
        if self.halted: return False, self.halt_reason
        self.peak_equity = max(self.peak_equity, equity)
        if equity < self.peak_equity * (1 - self.policy.max_drawdown_pct):
            self.halted, self.halt_reason = True, "MAX_DRAWDOWN_CIRCUIT_BREAKER"
            return False, self.halt_reason
        if equity < self.day_start_equity * (1 - self.policy.daily_loss_limit_pct):
            self.halted, self.halt_reason = True, "DAILY_LOSS_CIRCUIT_BREAKER"
            return False, self.halt_reason
        if proposed_exposure_usd > equity * self.policy.max_exposure_pct:
            return False, "EXPOSURE_LIMIT"
        return True, "OK"
    def position_size(self, equity, stop_distance_pct):
        """Size so that hitting the stop loses at most risk_per_trade_pct of equity."""
        if stop_distance_pct <= 0: return 0.0
        risk_usd = equity * self.policy.risk_per_trade_pct
        return min(equity * self.policy.max_exposure_pct, risk_usd / stop_distance_pct)

# ---------- paper account / backtest ----------
@dataclass
class PaperAccount:
    name: str
    cash: float = 800.0
    units: float = 0.0
    fees_paid: float = 0.0
    trades: int = 0
    wins: int = 0
    realized: float = 0.0
    entry_cost: float = 0.0
    equity_curve: list = field(default_factory=list)
    def equity(self, price): return self.cash + self.units * price
    def buy(self, price, usd, fee_rate, slippage):
        px = price * (1 + slippage)
        fee = usd * fee_rate
        if usd + fee > self.cash or usd <= 0: return False
        self.cash -= usd + fee; self.units += usd / px
        self.fees_paid += fee; self.entry_cost += usd + fee; self.trades += 1
        return True
    def sell_all(self, price, fee_rate, slippage):
        if self.units <= 0: return False
        px = price * (1 - slippage)
        gross = self.units * px; fee = gross * fee_rate
        pnl = gross - fee - self.entry_cost
        self.cash += gross - fee; self.fees_paid += fee
        self.realized += pnl; self.wins += 1 if pnl > 0 else 0
        self.units = 0.0; self.entry_cost = 0.0; self.trades += 1
        return True

def backtest(name, signal_fn, candles, fee_rate=0.006, slippage=0.0005,
             stop_pct=0.02, warmup=40):
    """Long/flat, signal at bar t executes at bar t+1 open (no look-ahead).
    Default fee 0.60% taker = Coinbase Advanced entry-tier assumption, labeled as such."""
    acct = PaperAccount(name)
    risk = RiskEngine()
    holding = False; entry_price = None; pending = None; cur_day = None
    for i in range(warmup, len(candles)):
        bar = candles[i]
        day = bar["ts"] // 86400
        if day != cur_day:
            cur_day = day
            risk.day_start_equity = acct.equity(bar["open"])
            if risk.halt_reason == "DAILY_LOSS_CIRCUIT_BREAKER":
                risk.halted, risk.halt_reason = False, ""
        if pending is not None:
            px = bar["open"]
            if pending == 1 and not holding:
                eq = acct.equity(px)
                ok, _ = risk.check(eq, eq)
                if ok:
                    size = risk.position_size(eq, stop_pct)
                    if acct.buy(px, size, fee_rate, slippage):
                        holding, entry_price = True, px
            elif pending == 0 and holding:
                acct.sell_all(px, fee_rate, slippage); holding = False
            pending = None
        # stop-loss check on bar low
        if holding and entry_price and bar["low"] < entry_price * (1 - stop_pct):
            acct.sell_all(entry_price * (1 - stop_pct), fee_rate, slippage)
            holding = False
        sig = signal_fn(candles[:i+1])
        if sig is not None:
            pending = sig
        acct.equity_curve.append(acct.equity(bar["close"]))
    last = candles[-1]["close"]
    if holding: acct.sell_all(last, fee_rate, slippage)
    eq = acct.equity(last)
    curve = acct.equity_curve or [800.0]
    peak, maxdd = curve[0], 0.0
    for v in curve:
        peak = max(peak, v); maxdd = max(maxdd, (peak - v) / peak if peak else 0)
    return {
        "strategy": name, "initial": 800.0, "final_equity": round(eq, 2),
        "net_return_pct": round((eq/800 - 1) * 100, 3),
        "max_drawdown_pct": round(maxdd * 100, 3),
        "trades": acct.trades, "round_trip_wins": acct.wins,
        "fees_paid": round(acct.fees_paid, 2),
        "halted": risk.halted, "halt_reason": risk.halt_reason,
        "bars": len(candles) - warmup,
    }

def buy_and_hold(candles, weights, fee_rate=0.006, slippage=0.0005, warmup=40):
    start = candles[warmup]; end = candles[-1]
    total = 0.0
    for sym, w in weights.items():
        s, e = start[sym], end[sym]
        usd = 800 * w; units = usd / (s * (1 + slippage))
        gross = units * e * (1 - slippage)
        total += gross - gross * fee_rate - usd * fee_rate
    return round(total, 2)
