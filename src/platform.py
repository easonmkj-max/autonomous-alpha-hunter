"""Platform layer: universe registry, execution cost models, portfolio risk.
Research/paper only. No live order code."""
from dataclasses import dataclass, field

UNIVERSE = {
    "crypto": ["BTC-USD", "ETH-USD", "SOL-USD"],  # + top-liquidity later, pre-registered
    "equity_index_proxy": ["SPX500", "NAS100", "RUSSELL2000"],
    "metals": ["XAUUSD", "XAGUSD"],
    "fx": ["EURUSD", "USDJPY", "GBPUSD"],
    "future": ["BONDS", "COMMODITIES", "SECTOR_ETFS", "INDIVIDUAL_EQUITIES"],
}
# Data availability today: crypto via Coinbase public API only.
# XAUUSD/EURUSD/NAS100 require a data source decision (AAH-005 blocked on original files + data).

@dataclass
class ExecutionCostModel:
    market: str
    fee_rate: float = 0.0        # maker/taker or commission, fraction of notional
    spread_bps: float = 0.0
    slippage_bps: float = 5.0
    overnight_rate: float = 0.0  # swap/financing per day, fraction
    def round_trip_cost(self, notional, holding_days=0):
        return notional * (2*self.fee_rate + self.spread_bps/10000
                           + 2*self.slippage_bps/10000
                           + self.overnight_rate*holding_days)

COST_MODELS = {
    "crypto_taker": ExecutionCostModel("crypto", fee_rate=0.006, spread_bps=2, slippage_bps=5),
    "crypto_maker": ExecutionCostModel("crypto", fee_rate=0.004, spread_bps=2, slippage_bps=2),
    "fx": ExecutionCostModel("fx", fee_rate=0.00003, spread_bps=1, slippage_bps=1, overnight_rate=0.00005),
    "index_cfd": ExecutionCostModel("index_cfd", fee_rate=0.0, spread_bps=2, slippage_bps=2, overnight_rate=0.0002),
    "equity_etf": ExecutionCostModel("equity", fee_rate=0.0, spread_bps=2, slippage_bps=2),
}
# NOTE: FX/index/equity parameters are placeholders for structure, NOT verified broker terms.
# Must be replaced with actual account terms before any experiment using them.

@dataclass
class PortfolioRisk:
    capital: float = 800.0
    risk_per_trade_pct: float = 0.0025   # research baseline 0.25%-0.50%
    max_portfolio_heat_pct: float = 0.02
    positions: list = field(default_factory=list)  # {symbol, risk_usd, group}
    def heat(self): return sum(p["risk_usd"] for p in self.positions)
    def effective_exposure(self, correlations=None):
        """Heat adjusted: positions in same correlation group count with sqrt(n) discount
        removed -- i.e. fully additive (conservative). Independent groups: root-sum-square."""
        groups = {}
        for p in self.positions:
            groups[p.get("group", p["symbol"])] = groups.get(p.get("group", p["symbol"]), 0) + p["risk_usd"]
        return (sum(v*v for v in groups.values())) ** 0.5
    def approve(self, symbol, risk_usd, group=None, drawdown_pct=0.0):
        scale = drawdown_risk_scale(drawdown_pct)
        if scale == 0: return False, "DRAWDOWN_CASH_MODE"
        if risk_usd > self.capital * self.risk_per_trade_pct * scale:
            return False, "PER_TRADE_RISK_LIMIT"
        if self.heat() + risk_usd > self.capital * self.max_portfolio_heat_pct * scale:
            return False, "PORTFOLIO_HEAT_LIMIT"
        return True, "OK"

def drawdown_risk_scale(dd_pct):
    """Candidate scaling to be validated by Monte Carlo/forward test, not final truth."""
    if dd_pct < 3: return 1.0
    if dd_pct < 5: return 0.5
    if dd_pct < 8: return 0.25
    return 0.0  # research/cash mode
