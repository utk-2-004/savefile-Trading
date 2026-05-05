# ema_crossover.py

## ELI5 Summary
This is the math file for the "EMA CrossOver" strategy. It draws two moving average lines: a fast one and a slow one. When the fast line crosses above the slow line, it means momentum is shifting upwards, so it buys. When the fast line drops below the slow line, it sells.

## Industry-Level Documentation

### 1. Overview
`app/modules/backtest/strategies/ema_crossover.py` implements a standard dual Exponential Moving Average momentum strategy.

### 2. Nomenclature & Structure
- **EMA**: Exponential Moving Average (weights recent data more heavily than older data).
- **Crossover Utility**: Utilizes the built-in `crossover` helper from `backtesting.lib` for cleaner boolean logic.

### 3. Dependencies & Imports
- **Pandas**: `series.ewm()`.
- **backtesting.lib**: `crossover`.
- **Models**: `BaseStrategy`.

### 4. Key Components / Functions / Classes

#### `EMACrossoverStrategy`
- **`init()`**: Registers two separate indicators (`ema_fast` and `ema_slow`). Uses custom hex colors for the interactive Bokeh chart plotting.
- **`next()`**:
  - **Buy Condition**: `crossover(self.ema_fast, self.ema_slow)` (Fast line crosses above Slow line).
  - **Sell Condition**: `crossover(self.ema_slow, self.ema_fast)` (Slow line crosses above Fast line).

### 5. Execution Flow / Logic
1. `init` computes both EMAs using Pandas `ewm(span=period, adjust=False).mean()`.
2. Engine steps through `next()`.
3. If fast line jumps over slow line, `execute_buy()` is triggered.
