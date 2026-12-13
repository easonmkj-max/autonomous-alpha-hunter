# Architecture
src/core.py: market data fetch, features, strategies, RiskEngine, PaperAccount, backtest.
run_experiment.py: fetch -> snapshot data/ -> backtest arena -> reports/ JSON.
tests/: risk + accounting + look-ahead tests. Planned split into src subpackages when modules grow; empty placeholder dirs mark target layout.
No live execution module exists; adding one requires separate Founder approval gate.
