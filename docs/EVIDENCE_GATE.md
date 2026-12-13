# Evidence Gate
States: RESEARCH -> BACKTESTING -> FAILED/BLOCKED -> PAPER_APPROVED -> PAPER_RUNNING -> LIVE_REVIEW_REQUIRED.
Gate1 data integrity (timestamps, gaps, look-ahead, survivorship). Gate2 backtest with fees/spread/slippage/min-order/latency. Gate3 OOS + walk-forward + multiple-testing + calibration; test set never used for tuning. Gate4 regime/stress (bull/bear/range/vol/liquidity/API failure). Gate5 forward paper on live quotes.
48h profit is an observation, never proof of positive EV. Failed strategies and experiment counts are retained.
Current: all 4 baseline strategies = BACKTESTING/FAILED on Experiment 001 window. None PAPER_APPROVED.
