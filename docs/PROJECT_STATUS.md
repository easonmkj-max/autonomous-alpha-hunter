# Autonomous Alpha Hunter V1.0 — Project Status (2026-12-13)
Paper only. Real funds: $0. No live-order code exists in this codebase.
## Done
- Public Coinbase market data verified live (BTC/ETH/SOL hourly candles, no auth).
- Core engine: features, 4 baseline strategies, independent RiskEngine, paper account, no-look-ahead backtest (signal t -> execute t+1 open).
- Risk: $4/trade budget (0.5%), daily -3% breaker (resets by UTC day), cumulative -5% drawdown breaker, kill switch, exposure cap, 1x.
- Costs: 0.60% taker fee assumption (Coinbase Advanced entry tier, VERIFY vs account), 0.05% slippage.
- Tests: 5/5 pass (risk sizing, breakers, kill switch, no look-ahead, fee accounting).
- Experiment 001 backtest run; results in reports/EXPERIMENT_001_RESULTS.json.
## Blocked / unverified
- Existing project files (交易助手项目说明书.pdf, tar.gz, 金融.txt): NOT FOUND in workspace. BLOCKED until Founder uploads.
- GitHub: connector not connected; no repo access, no PR possible yet.
- Social-media cases (Bilibili MT5 20%/mo, X 100 trades, X decision tree): UNVERIFIED, not used as evidence.
- Coinbase authenticated APIs, sandbox, fee tier, CA eligibility: not verified (no credentials, by design phase 1).
## Verdict so far
Cash benchmark beat 11 of 12 strategy-symbol combos. No strategy passes Evidence Gate. No paper promotion, no live review.

## Update 2026-12-13 (Experiments 002-004)
Multi-year daily IS/OOS + RS rotation + pairs + ML walk-forward complete and pushed to GitHub (easonmkj-max/autonomous-alpha-hunter, private). Workflows not pushed: GitHub App lacks workflows permission (403). Verdict unchanged: 0 strategies pass Evidence Gate; cash remains champion on risk-adjusted basis; momentum = loss avoidance; ML accuracy <50% and correctly never traded.
