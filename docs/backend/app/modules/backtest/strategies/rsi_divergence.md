# rsi_divergence.py

## ELI5 Summary
This is the math file for the "RSI Divergence" strategy. It calculates a momentum score (from 0 to 100) for Bitcoin. If the score drops too low (e.g., below 30), it considers Bitcoin "oversold" and buys it. If the score jumps too high (above 70), it considers it "overbought" and sells it.

## Industry-Level Documentation

### 1. Overview
`app/modules/backtest/strategies/rsi_divergence.py` implements the classic Relative Strength Index mean-reversion strategy as a subclass of `BaseStrategy`.

### 2. Nomenclature & Structure
- **Vectorized Indicators**: `_calc_rsi_series` is implemented purely in Pandas rather than using nested loops, ensuring high performance during backtesting runs.
- **State Machine**: The `next()` loop evaluates conditions on `[-1]` (current incomplete bar) and `[-2]` (last completed bar) to detect crossovers accurately.

### 3. Dependencies & Imports
- **Pandas/Numpy**: For vectorized exponential math.
- **Models**: `BaseStrategy`.

### 4. Key Components / Functions / Classes

#### `_calc_rsi_series(...)`
- Standard 14-period RSI mathematical implementation using Pandas `rolling().mean()` over price diffs.

#### `RSIDivergenceStrategy`
- **`init()`**: Validates that parameters are sane (e.g., `0 < oversold < overbought < 100`). Registers the RSI indicator via `self.I()` so it gets plotted on the resulting Bokeh chart.
- **`next()`**: 
  - **Buy Condition**: `self.rsi[-2] <= self.oversold and self.rsi[-1] > self.oversold` (RSI crossed up out of the oversold zone).
  - **Sell Condition**: `self.rsi[-2] >= self.overbought and self.rsi[-1] < self.overbought` (RSI crossed down out of the overbought zone).

### 5. Execution Flow / Logic
1. `init` computes the RSI array for the entire historical dataset instantly.
2. `backtesting.py` begins iterating `next()` bar-by-bar.
3. If RSI dips below 30 on Tuesday, nothing happens.
4. If RSI bounces back up to 31 on Wednesday, `next()` detects the upward crossover and calls `self.execute_buy()`.
