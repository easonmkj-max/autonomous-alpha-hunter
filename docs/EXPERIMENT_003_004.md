# Experiment 003/004 — RS Rotation, Pairs, ML (daily, 1,456 bars, 2022-12-15..2026-12-13)
## RS rotation (weekly rebalance, trend filter, hold strongest or cash)
- Full allocation: +76% to +162% net BUT max drawdown 34-64% and fees $423-$1,769. Violates risk policy; not comparable to $800/$4-risk sizing. Rejected as configured.
- Walk-forward folds (lb30): +205%, +4.8%, +53%, -19.8% — last fold (bear regime) negative; fold variance huge.
- Risk-capped (liquidate+halt at -5% drawdown): alloc 10% gave +12% to +31% before eventually halting; alloc 25% halted at -5% to -6%. Outcome is allocation-path dependent = fragile, not validated alpha.
## Pairs ETH/BTC z-score long-only
-5.3% net, 26% DD, 44 trades. FAILED.
## ML logistic direction (expanding walk-forward, refit 90d, 1,155 days)
Direction accuracy BTC 47.7%, ETH 47.8%, SOL 49.2% — below coin flip; probability never exceeded 0.55 trade threshold, zero trades, cash preserved. Model correctly refused to trade; no edge found. FAILED as alpha, PASSED as discipline.
## Benchmarks full window
Buy&hold BTC +118.6%, ETH -2.4%, SOL +176.4% (with -60%+ drawdowns inside). Cash 0%.
## Overall verdict after Experiments 001-004
No strategy passes Evidence Gate for paper promotion. Survivors as research candidates only: (1) momentum trend filter = drawdown avoidance; (2) RS rotation at small allocation = unvalidated, regime-fragile. Everything else failed and is retained in record.
Next legitimate steps: longer multi-asset universe (top-20 liquid), walk-forward with pre-registered parameters, maker-fee execution research, forward paper observation only. Live trading remains unauthorized; no live code path.
