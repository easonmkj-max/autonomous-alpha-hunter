# Experiment 002 — Does momentum have edge after costs?
Data: BTC/ETH/SOL daily, 1,456 bars, 2022-12-15 to 2026-12-13 (Coinbase public API). IS first 70%, OOS from 2025-10-02.
## Findings
1. Design flaw found: 2% stop on daily bars is inside normal daily volatility; nearly every trade stopped out, all combos hit -5.61% drawdown breaker. Stop width must scale with timeframe volatility; position size = $4 risk / stop distance, so wider stop = smaller position.
2. OOS window was a severe bear market: buy&hold BTC -60.5%, ETH -67.3%, SOL -75.5%. Momentum trend filter avoided most of it (best OOS: SOL 10/30 stop15% +0.13%, BTC 20/50 stop15% -0.04%) — drawdown avoidance, not positive alpha vs cash.
3. IS (2022-12 to 2025-10) momentum was positive with sane stops (BTC +3.5~6.4%, SOL +9~25%), but IS performance did not transfer to OOS as profit, only as loss avoidance. Classic regime dependence.
4. Fees matter less at daily frequency with wide stops ($1.5-6 per combo) than hourly Experiment 001 ($12-28).
## Verdict
No strategy passes Evidence Gate. Momentum retained as risk-off filter candidate, not as return engine. Next: cross-asset relative strength rotation + volatility-targeted sizing; walk-forward instead of single split.
