# color.py

## ELI5 Summary
This is a high-speed test strategy. It doesn't look at complex math; it just looks at the color of the candlesticks. If it sees three green candles in a row, it buys. If it sees three red candles in a row, it sells.

## Industry-Level Documentation

### 1. Overview
`app/modules/backtest/strategies/color.py` implements a simple heuristic momentum strategy. It is primarily used to generate high-frequency signals for system testing, latency benchmarking, and UI development.

### 2. Nomenclature & Structure
- **Vectorized Signal Generation**: This is a legacy implementation that overrides `generate_signals` to return a full Pandas DataFrame of signals, rather than using the `backtesting.py` `next()` loop pattern. It illustrates an alternative (though less conventional) way of processing data.

### 3. Dependencies & Imports
- **Pandas**: Matrix operations.
- **Models**: `BaseStrategy`.

### 4. Key Components / Functions / Classes

#### `ColorStrategy`
- **`generate_signals()`**:
  1. Computes `is_bullish` (close > open) and `is_bearish` (close < open).
  2. Uses `.rolling(window=lookback).sum()` to count consecutive occurrences.
  3. Returns a DataFrame containing `1` (Buy), `-1` (Sell), or `0` (Hold) signals.
