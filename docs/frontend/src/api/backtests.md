# backtests.js

## ELI5 Summary
This file is the translator between the frontend pages and the backend server specifically for "Backtests" (historical trading simulations). When you ask to see your past tests, run a new one, or delete an old one, this file knows exactly how to format that request and send it to the server.

## Industry-Level Documentation

### 1. Overview
`backtests.js` encapsulates all HTTP communication and React Query hook definitions related to the backtesting domain. It relies on the pre-configured `axiosClient` (`api`) and `@tanstack/react-query` to manage data fetching, caching, and background synchronization.

### 2. Nomenclature & Structure
- **Custom Hooks**: Functions are prefixed with `use` (e.g., `useBacktests`, `useRunBacktest`) to indicate they are React Query hooks intended to be invoked inside React functional components.

### 3. Dependencies & Imports
- **React Query**: `useQuery`, `useMutation`, `useQueryClient`.
- **Axios Instance**: `api` imported from `../lib/axiosClient`.

### 4. Key Components / Functions / Classes

#### `useBacktests(limit, offset)`
- **Purpose**: Fetches a paginated list of historical backtest runs.
- **Cache Key**: `['backtests', limit, offset]`.

#### `useBacktestDetail(id)`
- **Purpose**: Fetches the deep-dive statistics (metrics, parameters, HTML chart) for a specific run. Only executes if `id` is truthy.

#### `useRunBacktest()`
- **Purpose**: Exposes a mutation function to submit a new backtest payload.
- **Side Effect**: On success, it calls `queryClient.invalidateQueries({ queryKey: ['backtests'] })` to force the list view to refresh and show the newly created run.

#### `useDeleteBacktest()`
- **Purpose**: Mutation to delete a specific backtest record by ID, followed by cache invalidation.

### 5. Execution Flow / Logic
1. A React component (like `BacktestList.jsx`) invokes `useBacktests()`.
2. React Query checks its cache. If empty or stale, it triggers the `queryFn`.
3. The `queryFn` executes the Axios request to `/backtests`.
4. The response is cached and returned to the component.
5. If the user creates a new backtest, `useRunBacktest().mutate(payload)` is called. The successful POST request triggers cache invalidation, causing step 2 to run again automatically, keeping the UI in sync.
