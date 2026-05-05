# base.py

## ELI5 Summary
This is the master template for all trading strategies in our system. Instead of writing the rules for how to buy or sell from scratch every time we invent a new strategy, we put the common rules here. Every other strategy (like RSI or MACD) copies this template and just adds its own specific math.

## Industry-Level Documentation

### 1. Overview
`app/modules/backtest/strategies/base.py` defines `BaseStrategy`, an abstract base class inheriting from `backtesting.Strategy`. It encapsulates common execution logic, parameter validation hooks, and Binance Spot market constraints, ensuring all concrete strategies behave uniformly during simulation.

### 2. Nomenclature & Structure
- **Binance Spot Constraints**: Unlike futures markets, Spot trading does not allow short selling or holding multiple directional positions concurrently. The base class strictly enforces `if self.position.is_long: return` on buys, and ignores sell signals if flat.
- **Dynamic Sizing**: Implements logic to read `_order_size_mode` injected dynamically by the orchestrator, executing trades based on either a static USDT amount or a percentage of current equity.

### 3. Dependencies & Imports
- **backtesting.py**: `Strategy` base class.

### 4. Key Components / Functions / Classes

#### `get_source_series()`
- **Purpose**: Helper method to map the user's `source` string preference (e.g., "CLOSE", "OPEN", "HL2") to the corresponding Pandas series inside the `backtesting.py` `self.data` object.

#### `execute_buy()`
- **Purpose**: Unified entry routine for long positions.
- **Logic**:
  1. Checks Spot market constraint: ignores the signal if already long.
  2. Evaluates `_order_size_mode`.
  3. If `PERCENT_EQUITY`, converts the percentage (e.g., 50%) into a fraction (0.50) and caps it at `0.9999` (due to `backtesting.py` margin limits).
  4. If `STATIC_USDT`, computes `size_fraction = usdt_size / self.equity` and buys.

#### `execute_sell()`
- **Purpose**: Unified exit routine for long positions.
- **Logic**: Checks if `is_long` is True. If so, calls `self.position.close()`. Does NOT execute `self.sell()` because Spot markets do not allow shorting.

### 5. Execution Flow / Logic
This class is never instantiated directly. Concrete strategies inherit from it. When `EMACrossoverStrategy.next()` fires a bullish signal, it calls `self.execute_buy()`, which bubbles up to this base class to handle the sizing math and spot market constraints.
