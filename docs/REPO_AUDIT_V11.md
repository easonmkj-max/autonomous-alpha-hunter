# Repository Audit vs V1.1 Design (2026-12-13)
## Already done
Evidence Gate discipline, no-lookahead execution, independent RiskEngine + kill switch, cost-inclusive backtests, locked experiment history 001-004, GitHub private repo with all code/results.
## Conflicts / gaps found
1. No Strategy/Experiment Registry, no promotion contract -> added docs/STRATEGY_REGISTRY.md, EXPERIMENT_REGISTRY.md, PROMOTION_CONTRACT.md.
2. Metrics were return/DD only -> src/research.py adds CAGR/Ulcer/Sharpe/Sortino/Calmar/expectancy/PF/median + Monte Carlo 10k + bootstrap CI + regime matrix + turnover efficiency.
3. Single cost model -> src/platform.py ExecutionCostModel per market (FX/index/equity params are placeholders, must verify broker terms before use).
4. Single-position risk only -> PortfolioRisk: per-trade 0.10-1.00% configurable (baseline 0.25-0.50%), portfolio heat, correlation-group effective exposure, drawdown risk scaling (candidate thresholds, to validate).
5. Crypto-only universe -> UNIVERSE registry (index/metals/FX reserved; data source not yet connected).
6. GitHub Actions 403: App lacks workflows write permission; cannot be fixed from API side. Minimal user web action below.
7. AAH-005 blocked: original files + XAU/EUR/NAS data.
## Reusable as-is
core.py engine/risk/paper, experiment scripts as locked history, cost assumptions for crypto, report discipline.
## Minimal-change implementation order (done in V1.1)
Registries+contract (docs) -> research stats module + run on AAH-001 -> platform layer (universe/costs/portfolio risk) -> AAH-005 plan. No existing results altered; no new strategy created; gate not lowered.
## GitHub Actions minimal user action (2 min, phone ok)
github.com -> repo -> Actions tab -> "set up a workflow yourself" -> name ci.yml -> paste contents of .github/workflows/ci.yml from local repo (ask Muse to send text) -> commit. Repeat for backtest.yml. No VPS, no terminal, no OpenClaw.
