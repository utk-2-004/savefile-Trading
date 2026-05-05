# bots.js

## ELI5 Summary
This file handles the communication for your live trading bots. It contains the instructions for asking the server for a list of your running bots, telling the server to create a brand new bot, or telling an existing bot to pause or stop entirely.

## Industry-Level Documentation

### 1. Overview
`bots.js` defines the React Query hooks for interacting with the core Bot management endpoints on the FastAPI backend. It manages the retrieval, creation, and state-mutation of live trading bot entities.

### 2. Nomenclature & Structure
- **Idempotency Keys**: Mutation functions explicitly accept an `idempotencyKey` parameter, which is injected into the HTTP headers to prevent double-execution of critical state changes (like spawning two bots) during network retries.

### 3. Dependencies & Imports
- **React Query**: `useQuery`, `useMutation`, `useQueryClient`.
- **Axios Instance**: `api` imported from `../lib/axiosClient`.

### 4. Key Components / Functions / Classes

#### `useBots()`
- **Purpose**: Fetches the current list of active algorithmic bots for the user. Caches under `['bots']`.

#### `useCreateBot()`
- **Purpose**: Submits a payload to spawn a new bot instance.
- **Parameters**: Expects an object `{ payload, idempotencyKey }`.
- **Headers**: Injects `'Idempotency-Key': idempotencyKey` into the Axios request config.

#### `useUpdateBotState()`
- **Purpose**: Mutates the operational state of an existing bot (e.g., transitioning it from `RUNNING` to `PAUSED` or `STOPPED`).
- **Invalidation**: On success, invalidates the `['bots']` query, causing the dashboard to instantly reflect the new state.

### 5. Execution Flow / Logic
1. The `BotDashboardPage` mounts and calls `useBots()`, rendering the list.
2. The user clicks "Pause" on a bot.
3. The component generates a `crypto.randomUUID()` and calls the mutation function from `useUpdateBotState()`.
4. The API request is dispatched with the `Idempotency-Key` header.
5. The backend validates the request, updates the database, and responds with a 200 OK.
6. React Query's `onSuccess` callback fires, invalidating the cache and forcing the UI to re-fetch the bots list, confirming the paused state visually.
