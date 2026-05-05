# strategies_db.py

## ELI5 Summary
This is the catalog file. When the frontend asks "What strategies do you have?", this file looks in the database and returns a list. It also includes the instructions on what buttons and sliders the frontend should draw for each strategy.

## Industry-Level Documentation

### 1. Overview
`app/api/v1/routes/strategies_db.py` provides read-only access to the `STRATEGIES` table. This catalogue acts as the source of truth for dynamic UI generation.

### 2. Nomenclature & Structure
- **JSON Schema**: The critical feature is the `parameter_schema` field, which contains a JSON Schema object defining the parameters (e.g., fast_period, slow_period) required by the Python engine for a specific algorithm.

### 3. Dependencies & Imports
- **CRUD Helpers**: `get_strategy_by_id`, `list_strategies`.

### 4. Key Components / Functions / Classes

#### `GET /` (`list_strategies_endpoint`)
- **Purpose**: Returns all seeded strategies.
- **Fallback Logic**: If the database is completely offline (e.g., during initial setup or testing), it imports the hardcoded static dictionary from `app.modules.backtest.strategies` and dynamically constructs `StrategyDB` objects in memory, ensuring the frontend still renders the Create Bot dropdowns.

#### `GET /{strategy_id}`
- **Purpose**: Returns the specific schema for a single strategy UUID, raising a 404 if not found.

### 5. Execution Flow / Logic
1. User navigates to Create Bot.
2. Frontend calls `GET /api/v1/strategies`.
3. Router queries DB.
4. Returns array containing items like `{ "name": "EMA Crossover", "parameter_schema": { "type": "object", "properties": { "fast_period": { "type": "integer" } } } }`.
5. Frontend parses the schema and renders integer inputs for the user.
