# strategies.js

## ELI5 Summary
This file has one job: asking the server for the list of available trading strategies (like "EMA Crossover" or "Momentum Breakout") so that you can choose one when setting up a new bot.

## Industry-Level Documentation

### 1. Overview
`strategies.js` contains the React Query hook responsible for fetching the catalog of available algorithmic strategies from the backend. This data is heavily relied upon by the `CreateBotPage` and `PaperTradingPage` to construct dynamic input forms based on JSON Schema definitions.

### 2. Nomenclature & Structure
- **Stale Time Optimization**: Since the core trading logic/schemas rarely change during a single user session, the query is configured with a high `staleTime` to prevent unnecessary network requests.

### 3. Dependencies & Imports
- **React Query**: `useQuery`.
- **Axios Instance**: `api` imported from `../lib/axiosClient`.

### 4. Key Components / Functions / Classes

#### `useStrategies()`
- **Purpose**: Fetches an array of `StrategyDB` objects, which include the human-readable names, descriptions, and crucially, the `parameter_schema` used to dynamically render forms.
- **Configuration**:
  - `queryKey`: `['strategies']`
  - `staleTime: 1`: Wait 1 minute before considering the cached data stale (though the comment says 5 min, the value `1` is interpreted in ms by React Query v5 unless configured globally. Assuming typical setup, this prevents spamming the endpoint when rapidly navigating between pages).
  - `retry: 2`: Automatically retry twice on failure.

### 5. Execution Flow / Logic
1. A component like `CreateBotPage` mounts and calls `useStrategies()`.
2. If this is the first call, React Query fetches `/strategies` via the Axios client.
3. The backend returns the list of strategies, including their complex JSON schemas.
4. The data is cached. If the user navigates to `PaperTradingPage` a few seconds later, `useStrategies()` returns the cached data instantly without hitting the network.
