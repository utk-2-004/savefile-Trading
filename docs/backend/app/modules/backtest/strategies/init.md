# __init__.py

## ELI5 Summary
This is the directory index for the strategies. If you build a brand new strategy, you have to add it to the list in this file. The rest of the app reads this list to know what strategies are available to show in the dropdown menus.

## Industry-Level Documentation

### 1. Overview
`app/modules/backtest/strategies/__init__.py` acts as the central registry for the strategy engine. It utilizes the Factory Pattern to map string identifiers (like `EMA_CROSSOVER`) to their respective Python class implementations.

### 2. Nomenclature & Structure
- **STRATEGY_REGISTRY**: A static dictionary mapping database `type_code` strings to uninstantiated `Type[BaseStrategy]` class references.
- **Encapsulation**: By exposing only `get_strategy_class` and `list_strategies`, the orchestrator engine doesn't need to know how many strategy files exist or what they are named.

### 3. Dependencies & Imports
- **Strategies**: Imports all concrete subclasses of `BaseStrategy`.

### 4. Key Components / Functions / Classes

#### `get_strategy_class(strategy_id)`
- Retrieves the class reference from the registry. Raises a descriptive `KeyError` if the ID is missing.

#### `list_strategies()`
- Returns a lightweight list of dictionaries containing metadata (`id`, `display_name`, `min_bars_required`) for all registered strategies. Used by API endpoints to populate frontend selection menus dynamically.
