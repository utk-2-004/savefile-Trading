# macd_signal.py

## ELI5 Summary
This is the math file for the "MACD Signal" strategy. It calculates two complicated lines based on momentum. When the blue line crosses over the orange line, momentum is exploding upwards, so it buys. When it crosses back down, momentum is dying, so it sells.

## Industry-Level Documentation

### 1. Overview
`app/modules/backtest/strategies/macd_signal.py` implements the standard Moving Average Convergence Divergence momentum strategy.

### 2. Nomenclature & Structure
- **MACD Line**: The difference between the fast EMA and the slow EMA.
- **Signal Line**: An EMA of the MACD Line itself.
- **Histogram**: The visual difference between the MACD line and the Signal line (omitted in `self.I()` to reduce chart clutter since only the crossover matters).

### 3. Dependencies & Imports
- **Pandas**: `series.ewm()`.
- **backtesting.lib**: `crossover`.
- **Models**: `BaseStrategy`.

### 4. Key Components / Functions / Classes

#### `MACDSignalStrategy`
- **`init()`**: Registers the MACD line and the Signal line. Sets `overlay=False` so they plot in a separate sub-chart panel below the main candlestick chart, rather than directly on top of the prices.
- **`next()`**:
  - **Buy Condition**: `crossover(self.macd, self.signal_line)` (MACD line crosses above the Signal line).
  - **Sell Condition**: `crossover(self.signal_line, self.macd)` (Signal line crosses above the MACD line).
