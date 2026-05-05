# bollinger_bands.py

## ELI5 Summary
This strategy draws an upper and lower "rubber band" around the price. If the price stretches too far and hits the bottom rubber band, the strategy assumes it will snap back up, so it buys. If it hits the top rubber band, it sells.

## Industry-Level Documentation

### 1. Overview
`app/modules/backtest/strategies/bollinger_bands.py` implements a mean-reversion strategy based on standard deviations from a Simple Moving Average.

### 2. Nomenclature & Structure
- **Standard Deviation (ddof=1)**: Uses Delta Degrees of Freedom = 1 for an unbiased sample variance calculation, standard in financial analysis.
- **Overlay Plotting**: The three bands (Upper, Mid, Lower) are configured with `overlay=True` in `self.I()` so they plot directly on top of the candlestick chart in the UI.

### 3. Dependencies & Imports
- **Pandas**: `.rolling().std()`.
- **Models**: `BaseStrategy`.

### 4. Key Components / Functions / Classes

#### `BollingerBandsStrategy`
- **`init()`**: Registers the three bands. Also registers a `self.prices_arr` proxy to map the raw Pandas series into the `backtesting.py` runtime array format so it can be indexed cleanly inside `next()`.
- **`next()`**:
  - **Buy Condition**: The previous closing price was above or equal to the previous lower band, but the *current* price dropped below the current lower band.
  - **Sell Condition**: The previous closing price was below or equal to the previous upper band, but the *current* price crossed above the current upper band.
