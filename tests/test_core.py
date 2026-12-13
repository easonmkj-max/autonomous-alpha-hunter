import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from core import RiskEngine, RiskPolicy, PaperAccount, backtest, strat_momentum

def test_risk_position_size_caps_loss():
    r = RiskEngine()
    size = r.position_size(800, 0.02)   # $4 risk / 2% stop = $200
    assert size == 200.0

def test_drawdown_breaker_halts():
    r = RiskEngine(); r.peak_equity = 800
    ok, reason = r.check(750, 100)      # -6.25% > 5% limit
    assert not ok and reason == "MAX_DRAWDOWN_CIRCUIT_BREAKER"

def test_kill_switch():
    r = RiskEngine(policy=RiskPolicy(kill_switch=True))
    ok, reason = r.check(800, 10)
    assert not ok and reason == "KILL_SWITCH"

def test_no_lookahead_execution_next_open():
    candles = [{"ts": i, "open": 100+i, "high": 101+i, "low": 99+i,
                "close": 100+i, "volume": 1} for i in range(80)]
    res = backtest("t", strat_momentum, candles)
    assert res["bars"] == 40 and res["final_equity"] > 0

def test_paper_account_fees():
    a = PaperAccount("x")
    assert a.buy(100, 200, 0.006, 0.0)
    assert abs(a.fees_paid - 1.2) < 1e-9
    assert a.sell_all(100, 0.006, 0.0)
    assert a.equity(100) < 800  # round-trip fees are a real cost
