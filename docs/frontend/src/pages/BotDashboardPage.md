# BotDashboardPage.jsx

## ELI5 Summary
This is your robot army command center. It shows you a list of all the automated trading bots you currently have running. You can see how much money they are making or losing in real-time, and you have big buttons to pause them or stop them completely if things go wrong.

## Industry-Level Documentation

### 1. Overview
`BotDashboardPage.jsx` provides a real-time command and control interface for deployed algorithmic trading bots. It fetches the state of all user bots and establishes a persistent Server-Sent Events (SSE) connection to listen for real-time notifications (like circuit breaker alerts or trade executions) pushed by the FastAPI backend.

### 2. Nomenclature & Structure
- **SSE Integration**: Uses the native browser `EventSource` API to maintain a unidirectional data stream from the server.
- **Idempotency**: Generates `crypto.randomUUID()` client-side to pass as idempotency keys for state mutations (pause/start/stop).

### 3. Dependencies & Imports
- **React**: `useEffect`, `useState`.
- **API**: `useBots` (fetches active bots), `useUpdateBotState` (mutates state), `useStrategies` (maps strategy IDs to human-readable names).
- **Stores**: `useAuthStore` to securely retrieve the JWT for the SSE connection.
- **Icons**: `Bot`, `Play`, `Pause`, `Square`, `Activity`, `AlertTriangle`, `Plus`.

### 4. Key Components / Functions / Classes

#### `BotDashboardPage`
- **Purpose**: Main component for live bot management.

#### `handleToggleState(bot)`
- **Purpose**: Flips a bot's state between `RUNNING` and `PAUSED`. It constructs a payload with an idempotency key and dispatches the mutation.

#### `handleStopBot(bot)`
- **Purpose**: Permanently terminates a bot (`STOPPED`). Demands a strict `window.confirm` modal from the user to prevent accidental destruction of live algorithmic sessions.

### 5. Execution Flow / Logic
1. **Initial Load**: Fetches the list of bots and the dictionary of available strategies.
2. **WebSocket/SSE Setup**: A `useEffect` hook depends on the user session. It instantiates an `EventSource` pointing to the backend's `/bots/events` endpoint, appending the JWT token as a query parameter (since SSE cannot inject custom auth headers). 
3. **SSE Handling**: When messages arrive:
   - If type is `ALERT` or `CIRCUIT_BREAKER`, a highly stylized, persistent toast notification pops up.
   - If type is `SUCCESS`, a standard toast appears.
4. **Rendering**: The bots are mapped into a grid of detailed cards.
   - Cards visually indicate whether the bot is on Testnet (Paper) or Mainnet (Live).
   - Card opacity drops if a bot is `STOPPED`.
   - The user interacts with the footer buttons (Play/Pause, Stop) to trigger state mutations.
