# Experiment Registry (locked history, do not edit results)
| Exp | Hypothesis | Universe/TF | Costs | Result | Rejection reason |
|---|---|---|---|---|---|
| 001 | Baseline strategies beat cash hourly | BTC/ETH/SOL 1h, 260 bars | 0.60% taker+0.05% slip | Cash beat 11/12 | Cost eats edge; MR breaker |
| 002 | Momentum edge after costs, IS/OOS | Daily 1,456 bars, OOS 2025-10+ | same | OOS ~cash, BH -60..-75% | Regime dependence; stop-width flaw found |
| 003 | RS rotation selects strength | Daily, weekly rebalance | 0.65%/leg | Full +76..162% DD34-64%; WF last fold -19.8% | Risk-policy violation; fragility |
| 004 | Pairs / ML direction | Daily | 0.65%/leg | Pairs -5.3%; ML acc <50% | No edge |
| V1.1 stats | MC/bootstrap/regime on AAH-001 | Daily 1,395 returns | switch cost approx | Bootstrap CI includes 0 x3 symbols; SOL MC ruin(20%DD) 57.9% at full alloc | Statistical insignificance |
