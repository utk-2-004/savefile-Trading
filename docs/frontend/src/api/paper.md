# paper.js

## ELI5 Summary
This file handles communications for the Paper Trading (simulation) mode. It fetches your virtual bot list, your fake portfolio balance, and allows you to securely save or delete your Binance API keys.

## Industry-Level Documentation

### 1. Overview
`paper.js` defines the React Query hooks necessary for the `PaperTradingPage`. It manages polling for ledger/portfolio data and the secure submission/revocation of third-party exchange credentials required to operate the testnet simulations.

### 2. Nomenclature & Structure
- **Auto-Polling**: Hooks like `usePaperBots` and `usePaperLedger` utilize React Query's `refetchInterval` to automatically pull fresh data periodically without manual user intervention.

### 3. Dependencies & Imports
- **React Query**: `useQuery`, `useMutation`, `useQueryClient`.
- **Axios Instance**: `api` imported from `../lib/axiosClient`.

### 4. Key Components / Functions / Classes

#### `usePaperBots()` & `usePaperLedger()`
- **Purpose**: Fetches active testnet bots and historical simulated trades.
- **Behavior**: Auto-polls the backend every 10,000ms (10 seconds) to ensure the UI remains reasonably fresh without relying on WebSockets.

#### `usePaperPortfolio(tf)`
- **Purpose**: Fetches the equity curve data for the simulated portfolio based on a specific timeframe (`tf`). Auto-polls every 60 seconds.

#### `useSubmitPaperKeys()`
- **Purpose**: Mutation to submit exchange API keys to the backend.
- **Security Note**: Keys are typically encrypted at rest on the backend; this frontend call transmits them over TLS.

#### `useRevokePaperKeys()`
- **Purpose**: Tells the backend to securely delete the user's stored exchange keys.

### 5. Execution Flow / Logic
1. The `PaperTradingPage` mounts and initializes the queries.
2. The initial fetch populates the dashboard.
3. Because `refetchInterval: 10000` is set, React Query silently makes a background GET request every 10 seconds.
4. If the data has changed (e.g., a paper bot executed a trade), React Query updates its cache and triggers a re-render of the React component, updating the UI.
5. Submitting or revoking keys triggers `queryClient.invalidateQueries({ queryKey: ['paper'] })`, forcing an immediate re-fetch of all paper-related data to accurately reflect the new connection state (e.g., showing a 404 error state if keys were revoked).
